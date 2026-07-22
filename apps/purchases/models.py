"""
Models for purchase management.
"""
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator
from apps.core.models import BaseModel
from apps.products.models import Product
from apps.suppliers.models import Supplier
from apps.inventory.models import Warehouse


class PurchaseOrder(BaseModel):
    """
    Purchase order / Bon de commande fournisseur.
    """
    class OrderStatus(models.TextChoices):
        DRAFT = 'DRAFT', _('Brouillon')
        PENDING = 'PENDING', _('En attente')
        APPROVED = 'APPROVED', _('Validée')
        ORDERED = 'ORDERED', _('Commandée')
        PARTIALLY_RECEIVED = 'PARTIALLY_RECEIVED', _('Partiellement reçue')
        RECEIVED = 'RECEIVED', _('Reçue')
        PARTIALLY_PAID = 'PARTIALLY_PAID', _('Partiellement payée')
        PAID = 'PAID', _('Payée')
        CANCELLED = 'CANCELLED', _('Annulée')
        COMPLETED = 'COMPLETED', _('Terminée')
    
    # Order number
    order_number = models.CharField(_("N° commande"), max_length=50, unique=True, blank=True)
    
    # Relations
    supplier = models.ForeignKey(
        Supplier,
        on_delete=models.PROTECT,
        related_name='purchase_orders',
        verbose_name=_("Fournisseur")
    )
    warehouse = models.ForeignKey(
        Warehouse,
        on_delete=models.PROTECT,
        related_name='purchase_orders',
        verbose_name=_("Entrepôt destination"),
        null=True,
        blank=True
    )
    
    # Status
    status = models.CharField(
        _("Statut"),
        max_length=25,
        choices=OrderStatus.choices,
        default=OrderStatus.DRAFT
    )
    
    # Dates
    order_date = models.DateField(_("Date de commande"), blank=True, null=True)
    expected_date = models.DateField(_("Date livraison prévue"), blank=True, null=True)
    received_date = models.DateField(_("Date de réception"), blank=True, null=True)
    
    # Financial
    subtotal = models.DecimalField(_("Sous-total"), max_digits=15, decimal_places=2, default=0)
    tax_amount = models.DecimalField(_("TVA"), max_digits=15, decimal_places=2, default=0)
    discount = models.DecimalField(_("Remise"), max_digits=15, decimal_places=2, default=0)
    shipping_cost = models.DecimalField(_("Frais de livraison"), max_digits=15, decimal_places=2, default=0)
    total_amount = models.DecimalField(_("Total"), max_digits=15, decimal_places=2, default=0)
    
    # Payment
    paid_amount = models.DecimalField(_("Montant payé"), max_digits=15, decimal_places=2, default=0)
    remaining_amount = models.DecimalField(_("Reste à payer"), max_digits=15, decimal_places=2, default=0)
    
    # Notes
    notes = models.TextField(_("Notes"), blank=True, null=True)
    internal_notes = models.TextField(_("Notes internes"), blank=True, null=True)
    
    # Supplier invoice reference
    supplier_invoice = models.CharField(_("Facture fournisseur"), max_length=100, blank=True, null=True)
    
    class Meta:
        verbose_name = _("Bon de commande")
        verbose_name_plural = _("Bons de commande")
        ordering = ['-created_at']
    
    def __str__(self):
        return f"BC-{self.order_number} - {self.supplier.company_name}"
    
    def save(self, *args, **kwargs):
        """Auto-generate order number and calculate totals."""
        if not self.order_number:
            self.order_number = self._generate_order_number()
        
        # Calculate financial totals
        self._calculate_totals()
        
        super().save(*args, **kwargs)
    
    def _generate_order_number(self):
        """Generate unique order number."""
        from datetime import datetime
        year = datetime.now().year
        count = PurchaseOrder.objects.filter(created_at__year=year).count() + 1
        return f"BC-{year}-{count:04d}"
    
    def _calculate_totals(self):
        """Calculate order totals from items."""
        if self.pk:
            items = self.items.all()
            self.subtotal = sum(item.total_price for item in items)
            self.total_amount = self.subtotal - self.discount + self.shipping_cost + self.tax_amount
            self.remaining_amount = self.total_amount - self.paid_amount
    
    def update_status(self):
        """Update order status based on received and paid amounts."""
        items = self.items.all()
        total_ordered = sum(item.quantity for item in items)
        total_received = sum(item.received_quantity for item in items)
        
        if self.status == 'CANCELLED':
            return
        
        if total_received == 0:
            if self.status in ['DRAFT', 'PENDING', 'APPROVED', 'ORDERED']:
                return
            self.status = self.OrderStatus.ORDERED
        elif total_received < total_ordered:
            self.status = self.OrderStatus.PARTIALLY_RECEIVED
        else:
            self.status = self.OrderStatus.RECEIVED
        
        if self.status in ['RECEIVED', 'PARTIALLY_RECEIVED']:
            if self.paid_amount >= self.total_amount:
                self.status = self.OrderStatus.PAID
            elif self.paid_amount > 0:
                self.status = self.OrderStatus.PARTIALLY_PAID
        
        if self.status == 'PAID' and total_received >= total_ordered:
            self.status = self.OrderStatus.COMPLETED
        
        self.save(update_fields=['status'])


class PurchaseItem(BaseModel):
    """
    Line item in a purchase order.
    """
    purchase_order = models.ForeignKey(
        PurchaseOrder,
        on_delete=models.CASCADE,
        related_name='items',
        verbose_name=_("Bon de commande")
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name='purchase_items',
        verbose_name=_("Produit")
    )
    
    # Quantities
    quantity = models.IntegerField(_("Quantité commandée"), validators=[MinValueValidator(1)])
    received_quantity = models.IntegerField(_("Quantité reçue"), default=0)
    
    # Pricing
    unit_price = models.DecimalField(_("Prix unitaire"), max_digits=15, decimal_places=2)
    total_price = models.DecimalField(_("Prix total"), max_digits=15, decimal_places=2, default=0)
    
    # Notes
    notes = models.TextField(_("Notes"), blank=True, null=True)
    
    class Meta:
        verbose_name = _("Ligne de commande")
        verbose_name_plural = _("Lignes de commande")
    
    def __str__(self):
        return f"{self.product.name} x{self.quantity}"
    
    def save(self, *args, **kwargs):
        """Calculate total price."""
        self.total_price = self.quantity * self.unit_price
        super().save(*args, **kwargs)
        # Update parent order totals
        self.purchase_order._calculate_totals()
        self.purchase_order.save(update_fields=['subtotal', 'total_amount', 'remaining_amount'])


class PurchaseReceipt(BaseModel):
    """
    Receipt of goods against a purchase order.
    """
    purchase_order = models.ForeignKey(
        PurchaseOrder,
        on_delete=models.CASCADE,
        related_name='receipts',
        verbose_name=_("Bon de commande")
    )
    warehouse = models.ForeignKey(
        Warehouse,
        on_delete=models.PROTECT,
        verbose_name=_("Entrepôt")
    )
    receipt_date = models.DateField(_("Date de réception"), auto_now_add=True)
    receipt_number = models.CharField(_("N° réception"), max_length=50, unique=True, blank=True)
    
    # Notes
    notes = models.TextField(_("Notes"), blank=True, null=True)
    
    class Meta:
        verbose_name = _("Réception")
        verbose_name_plural = _("Réceptions")
        ordering = ['-receipt_date']
    
    def __str__(self):
        return f"Réception {self.receipt_number}"
    
    def save(self, *args, **kwargs):
        if not self.receipt_number:
            self.receipt_number = self._generate_receipt_number()
        super().save(*args, **kwargs)
    
    def _generate_receipt_number(self):
        from datetime import datetime
        year = datetime.now().year
        count = PurchaseReceipt.objects.filter(created_at__year=year).count() + 1
        return f"REC-{year}-{count:04d}"


class PurchasePayment(BaseModel):
    """
    Payment made to a supplier.
    """
    class PaymentMethod(models.TextChoices):
        CASH = 'CASH', _('Espèces')
        BANK = 'BANK', _('Virement bancaire')
        CHECK = 'CHECK', _('Chèque')
        MOBILE = 'MOBILE', _('Mobile Money')
        OTHER = 'OTHER', _('Autre')
    
    purchase_order = models.ForeignKey(
        PurchaseOrder,
        on_delete=models.CASCADE,
        related_name='payments',
        verbose_name=_("Bon de commande")
    )
    amount = models.DecimalField(_("Montant"), max_digits=15, decimal_places=2)
    payment_date = models.DateField(_("Date de paiement"))
    payment_method = models.CharField(
        _("Mode de paiement"),
        max_length=20,
        choices=PaymentMethod.choices,
        default=PaymentMethod.CASH
    )
    reference = models.CharField(_("Référence"), max_length=100, blank=True, null=True)
    notes = models.TextField(_("Notes"), blank=True, null=True)
    
    class Meta:
        verbose_name = _("Paiement fournisseur")
        verbose_name_plural = _("Paiements fournisseurs")
        ordering = ['-payment_date']
    
    def __str__(self):
        return f"Paiement {self.amount} FCFA - {self.purchase_order.order_number}"
    
    def save(self, *args, **kwargs):
        """Update purchase order paid amount after saving payment."""
        super().save(*args, **kwargs)
        self._update_order_paid_amount()
    
    def _update_order_paid_amount(self):
        """Update the total paid amount on the purchase order."""
        order = self.purchase_order
        total_paid = order.payments.aggregate(total=models.Sum('amount'))['total'] or 0
        order.paid_amount = total_paid
        order.remaining_amount = order.total_amount - total_paid
        order.save(update_fields=['paid_amount', 'remaining_amount'])
        order.update_status()