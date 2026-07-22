"""
Models for sales management.
"""
from decimal import Decimal

from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator
from apps.core.models import BaseModel
from apps.products.models import Product
from apps.customers.models import Customer
from apps.inventory.models import Warehouse, StockItem, StockMovement


class Sale(BaseModel):
    """
    Sale / Vente model.
    """
    class SaleStatus(models.TextChoices):
        DRAFT = 'DRAFT', _('Brouillon')
        QUOTATION = 'QUOTATION', _('Devis')
        CONFIRMED = 'CONFIRMED', _('Confirmée')
        PROCESSING = 'PROCESSING', _('En préparation')
        DELIVERED = 'DELIVERED', _('Livrée')
        INVOICED = 'INVOICED', _('Facturée')
        PARTIALLY_PAID = 'PARTIALLY_PAID', _('Partiellement payée')
        PAID = 'PAID', _('Payée')
        CANCELLED = 'CANCELLED', _('Annulée')
        RETURNED = 'RETURNED', _('Retournée')
        COMPLETED = 'COMPLETED', _('Terminée')
    
    class SaleType(models.TextChoices):
        COUNTER = 'COUNTER', _('Vente au comptoir')
        ORDER = 'ORDER', _('Commande')
        QUOTATION = 'QUOTATION', _('Devis')
    
    # Sale number
    sale_number = models.CharField(_("N° vente"), max_length=50, unique=True, blank=True)
    sale_type = models.CharField(_("Type"), max_length=20, choices=SaleType.choices, default=SaleType.COUNTER)
    
    # Relations
    customer = models.ForeignKey(
        Customer, on_delete=models.PROTECT, related_name='sales',
        null=True, blank=True, verbose_name=_("Client")
    )
    warehouse = models.ForeignKey(
        Warehouse, on_delete=models.PROTECT, related_name='sales',
        verbose_name=_("Entrepôt")
    )
    
    # Status
    status = models.CharField(_("Statut"), max_length=25, choices=SaleStatus.choices, default=SaleStatus.DRAFT)
    
    # Dates
    sale_date = models.DateTimeField(_("Date de vente"), auto_now_add=True)
    delivery_date = models.DateField(_("Date livraison"), blank=True, null=True)
    
    # Financial
    subtotal = models.DecimalField(_("Sous-total"), max_digits=15, decimal_places=2, default=0)
    discount = models.DecimalField(_("Remise"), max_digits=15, decimal_places=2, default=0)
    discount_percent = models.DecimalField(_("Remise (%)"), max_digits=5, decimal_places=2, default=0)
    tax_amount = models.DecimalField(_("TVA"), max_digits=15, decimal_places=2, default=0)
    total_amount = models.DecimalField(_("Total"), max_digits=15, decimal_places=2, default=0)
    
    # Payment
    paid_amount = models.DecimalField(_("Montant payé"), max_digits=15, decimal_places=2, default=0)
    remaining_amount = models.DecimalField(_("Reste à payer"), max_digits=15, decimal_places=2, default=0)
    payment_method = models.CharField(_("Mode de paiement"), max_length=30, blank=True, null=True)
    
    # Notes
    notes = models.TextField(_("Notes"), blank=True, null=True)
    
    class Meta:
        verbose_name = _("Vente")
        verbose_name_plural = _("Ventes")
        ordering = ['-sale_date']
    
    def __str__(self):
        return f"Vente {self.sale_number}"
    
    def save(self, *args, **kwargs):
        if not self.sale_number:
            self.sale_number = self._generate_sale_number()
        self._calculate_totals()
        super().save(*args, **kwargs)
    
    def _generate_sale_number(self):
        from datetime import datetime
        year = datetime.now().year
        count = Sale.objects.filter(created_at__year=year).count() + 1
        return f"VTE-{year}-{count:06d}"
    
    def _calculate_totals(self):
        if self.pk:
            items = self.items.all()
            self.subtotal = sum(item.total_price for item in items)
            if self.discount_percent > 0:
                self.discount = self.subtotal * (self.discount_percent / Decimal('100'))
            self.total_amount = self.subtotal - self.discount + self.tax_amount
            self.remaining_amount = self.total_amount - self.paid_amount
    
    def update_stock(self):
        """Update stock when sale is confirmed."""
        for item in self.items.all():
            # Create stock movement (OUT)
            StockMovement.objects.create(
                product=item.product,
                warehouse=self.warehouse,
                movement_type='OUT',
                quantity=item.quantity,
                unit_price=item.unit_price,
                reference=self.sale_number,
                description=f'Vente {self.sale_number}',
                created_by=self.created_by
            )


class SaleItem(BaseModel):
    """
    Line item in a sale.
    """
    sale = models.ForeignKey(Sale, on_delete=models.CASCADE, related_name='items', verbose_name=_("Vente"))
    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name='sale_items', verbose_name=_("Produit"))
    
    quantity = models.IntegerField(_("Quantité"), validators=[MinValueValidator(1)])
    unit_price = models.DecimalField(_("Prix unitaire"), max_digits=15, decimal_places=2)
    discount = models.DecimalField(_("Remise"), max_digits=15, decimal_places=2, default=0)
    total_price = models.DecimalField(_("Prix total"), max_digits=15, decimal_places=2, default=0)
    
    class Meta:
        verbose_name = _("Ligne de vente")
        verbose_name_plural = _("Lignes de vente")
    
    def __str__(self):
        return f"{self.product.name} x{self.quantity}"
    
    def save(self, *args, **kwargs):
        self.total_price = (self.quantity * self.unit_price) - self.discount
        super().save(*args, **kwargs)
        self.sale._calculate_totals()
        self.sale.save(update_fields=['subtotal', 'discount', 'total_amount', 'remaining_amount'])


class SalePayment(BaseModel):
    """
    Payment received from customer.
    """
    class PaymentMethod(models.TextChoices):
        CASH = 'CASH', _('Espèces')
        BANK = 'BANK', _('Virement bancaire')
        CHECK = 'CHECK', _('Chèque')
        MOBILE = 'MOBILE', _('Mobile Money')
        CREDIT_CARD = 'CREDIT_CARD', _('Carte bancaire')
        OTHER = 'OTHER', _('Autre')
    
    sale = models.ForeignKey(Sale, on_delete=models.CASCADE, related_name='payments', verbose_name=_("Vente"))
    amount = models.DecimalField(_("Montant"), max_digits=15, decimal_places=2)
    payment_date = models.DateTimeField(_("Date de paiement"), auto_now_add=True)
    payment_method = models.CharField(_("Mode de paiement"), max_length=20, choices=PaymentMethod.choices, default=PaymentMethod.CASH)
    reference = models.CharField(_("Référence"), max_length=100, blank=True, null=True)
    notes = models.TextField(_("Notes"), blank=True, null=True)
    
    class Meta:
        verbose_name = _("Paiement client")
        verbose_name_plural = _("Paiements clients")
        ordering = ['-payment_date']
    
    def __str__(self):
        return f"Paiement {self.amount} FCFA - {self.sale.sale_number}"
    
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        self._update_sale_paid_amount()
    
    def _update_sale_paid_amount(self):
        sale = self.sale
        total_paid = sale.payments.aggregate(total=models.Sum('amount'))['total'] or 0
        sale.paid_amount = total_paid
        sale.remaining_amount = sale.total_amount - total_paid
        
        if sale.paid_amount >= sale.total_amount and sale.total_amount > 0:
            sale.status = Sale.SaleStatus.PAID
        elif sale.paid_amount > 0:
            sale.status = Sale.SaleStatus.PARTIALLY_PAID
        
        sale.save(update_fields=['paid_amount', 'remaining_amount', 'status'])