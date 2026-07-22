"""
Models for inventory management.
"""
from datetime import date

from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator
from apps.core.models import BaseModel
from apps.products.models import Product


class Warehouse(BaseModel):
    """
    Storage warehouse/location.
    """
    name = models.CharField(_("Nom"), max_length=200)
    code = models.CharField(_("Code"), max_length=20, unique=True)
    address = models.TextField(_("Adresse"), blank=True, null=True)
    city = models.CharField(_("Ville"), max_length=100, blank=True, null=True)
    phone = models.CharField(_("Téléphone"), max_length=30, blank=True, null=True)
    email = models.EmailField(_("Email"), blank=True, null=True)
    
    # Manager
    manager_name = models.CharField(_("Nom du responsable"), max_length=100, blank=True, null=True)
    manager_phone = models.CharField(_("Téléphone responsable"), max_length=30, blank=True, null=True)
    
    # Status
    is_active = models.BooleanField(_("Actif"), default=True)
    is_default = models.BooleanField(_("Entrepôt par défaut"), default=False)
    
    # Notes
    notes = models.TextField(_("Notes"), blank=True, null=True)
    
    class Meta:
        verbose_name = _("Entrepôt")
        verbose_name_plural = _("Entrepôts")
        ordering = ['name']
    
    def __str__(self):
        return f"{self.name} ({self.code})"
    
    def save(self, *args, **kwargs):
        """Ensure only one default warehouse."""
        if self.is_default:
            Warehouse.objects.filter(is_default=True).update(is_default=False)
        super().save(*args, **kwargs)
    
    @property
    def total_products(self):
        """Return total distinct products in warehouse."""
        return self.stock_items.count()
    
    @property
    def total_quantity(self):
        """Return total quantity of all items."""
        return self.stock_items.aggregate(total=models.Sum('quantity'))['total'] or 0
    
    @property
    def total_value(self):
        """Return total stock value."""
        items = self.stock_items.select_related('product').all()
        return sum(item.quantity * item.product.cost_price for item in items)


class StockItem(BaseModel):
    """
    Stock quantity for a product in a specific warehouse.
    """
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='stock_items',
        verbose_name=_("Produit")
    )
    warehouse = models.ForeignKey(
        Warehouse,
        on_delete=models.CASCADE,
        related_name='stock_items',
        verbose_name=_("Entrepôt")
    )
    quantity = models.IntegerField(
        _("Quantité"),
        default=0,
        validators=[MinValueValidator(0)]
    )
    min_quantity = models.IntegerField(
        _("Quantité minimum"),
        default=0,
        help_text=_("Alerte si stock inférieur à ce seuil")
    )
    max_quantity = models.IntegerField(
        _("Quantité maximum"),
        default=100
    )
    location = models.CharField(
        _("Emplacement"),
        max_length=100,
        blank=True,
        null=True,
        help_text=_("Ex: Allée A, Rayon 3, Étagère 2")
    )
    last_counted_at = models.DateTimeField(
        _("Dernier inventaire"),
        null=True,
        blank=True
    )
    
    class Meta:
        verbose_name = _("Article en stock")
        verbose_name_plural = _("Articles en stock")
        unique_together = ['product', 'warehouse']
        ordering = ['product__name']
    
    def __str__(self):
        return f"{self.product.name} - {self.warehouse.name}: {self.quantity}"
    
    @property
    def is_low_stock(self):
        """Check if stock is below minimum."""
        return self.quantity <= self.min_quantity
    
    @property
    def is_out_of_stock(self):
        """Check if out of stock."""
        return self.quantity <= 0
    
    @property
    def stock_value(self):
        """Calculate stock value for this item."""
        return self.quantity * self.product.cost_price
    
    def save(self, *args, **kwargs):
        """Update product's total stock after saving."""
        super().save(*args, **kwargs)
        self._update_product_stock()
    
    def delete(self, *args, **kwargs):
        """Update product's total stock after deletion."""
        product = self.product
        super().delete(*args, **kwargs)
        self._update_product_stock_for_product(product)
    
    def _update_product_stock(self):
        """Update the total current_stock on the product."""
        total = StockItem.objects.filter(
            product=self.product
        ).aggregate(total=models.Sum('quantity'))['total'] or 0
        Product.objects.filter(pk=self.product.pk).update(current_stock=total)
    
    @staticmethod
    def _update_product_stock_for_product(product):
        """Update total stock for a specific product."""
        total = StockItem.objects.filter(
            product=product
        ).aggregate(total=models.Sum('quantity'))['total'] or 0
        Product.objects.filter(pk=product.pk).update(current_stock=total)


class StockMovement(BaseModel):
    """
    Record of all stock movements (in, out, transfer, adjustment).
    """
    class MovementType(models.TextChoices):
        IN = 'IN', _('Entrée')
        OUT = 'OUT', _('Sortie')
        TRANSFER = 'TRANSFER', _('Transfert')
        ADJUSTMENT = 'ADJUSTMENT', _('Ajustement')
        RETURN = 'RETURN', _('Retour')
        LOSS = 'LOSS', _('Perte')
    
    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name='stock_movements',
        verbose_name=_("Produit")
    )
    warehouse = models.ForeignKey(
        Warehouse,
        on_delete=models.PROTECT,
        related_name='stock_movements',
        verbose_name=_("Entrepôt")
    )
    movement_type = models.CharField(
        _("Type de mouvement"),
        max_length=20,
        choices=MovementType.choices
    )
    quantity = models.IntegerField(
        _("Quantité"),
        validators=[MinValueValidator(1)]
    )
    reference = models.CharField(
        _("Référence"),
        max_length=100,
        blank=True,
        null=True,
        help_text=_("N° de commande, facture, etc.")
    )
    description = models.TextField(
        _("Description"),
        blank=True,
        null=True
    )
    
    # For transfers
    destination_warehouse = models.ForeignKey(
        Warehouse,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='transfers_received',
        verbose_name=_("Entrepôt destination")
    )
    
    # Unit price at time of movement
    unit_price = models.DecimalField(
        _("Prix unitaire"),
        max_digits=15,
        decimal_places=2,
        default=0
    )
    
    class Meta:
        verbose_name = _("Mouvement de stock")
        verbose_name_plural = _("Mouvements de stock")
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['movement_type']),
            models.Index(fields=['product']),
            models.Index(fields=['warehouse']),
            models.Index(fields=['created_at']),
        ]
    
    def __str__(self):
        return f"{self.get_movement_type_display()} - {self.product.name} x{self.quantity}"
    
    def save(self, *args, **kwargs):
        """Update stock quantities after saving movement."""
        is_new = self.pk is None
        super().save(*args, **kwargs)
        
        if is_new:
            self._apply_movement()
    
    def _apply_movement(self):
        """Apply the movement to stock quantities."""
        stock_item, created = StockItem.objects.get_or_create(
            product=self.product,
            warehouse=self.warehouse,
            defaults={'quantity': 0}
        )
        
        if self.movement_type == self.MovementType.IN:
            stock_item.quantity += self.quantity
        
        elif self.movement_type == self.MovementType.OUT:
            stock_item.quantity = max(0, stock_item.quantity - self.quantity)
        
        elif self.movement_type == self.MovementType.TRANSFER:
            # Remove from source
            stock_item.quantity = max(0, stock_item.quantity - self.quantity)
            
            # Add to destination
            if self.destination_warehouse:
                dest_item, _ = StockItem.objects.get_or_create(
                    product=self.product,
                    warehouse=self.destination_warehouse,
                    defaults={'quantity': 0}
                )
                dest_item.quantity += self.quantity
                dest_item.save()
        
        elif self.movement_type == self.MovementType.ADJUSTMENT:
            # Set exact quantity
            stock_item.quantity = self.quantity
        
        elif self.movement_type == self.MovementType.RETURN:
            stock_item.quantity += self.quantity
        
        elif self.movement_type == self.MovementType.LOSS:
            stock_item.quantity = max(0, stock_item.quantity - self.quantity)
        
        stock_item.save()

class ProductSerialNumber(BaseModel):
    """Numéro de série par produit."""
    product = models.ForeignKey(
        'products.Product', on_delete=models.CASCADE,
        related_name='serial_numbers', verbose_name=_("Produit")
    )
    serial_number = models.CharField(_("Numéro de série"), max_length=100, unique=True)
    lot_number = models.CharField(_("Numéro de lot"), max_length=50, blank=True, null=True)
    manufacturing_date = models.DateField(_("Date de fabrication"), blank=True, null=True)
    expiry_date = models.DateField(_("Date d'expiration"), blank=True, null=True)
    status = models.CharField(_("Statut"), max_length=20,
        choices=[('IN_STOCK', 'En stock'), ('SOLD', 'Vendu'), ('RETURNED', 'Retourné'), ('DAMAGED', 'Endommagé')],
        default='IN_STOCK')
    sale_item = models.ForeignKey('sales.SaleItem', on_delete=models.SET_NULL, null=True, blank=True,
        related_name='serial_numbers', verbose_name=_("Vendu dans"))
    notes = models.TextField(_("Notes"), blank=True, null=True)
    
    class Meta:
        verbose_name = _("Numéro de série")
        verbose_name_plural = _("Numéros de série")
    
    def __str__(self):
        return f"{self.product.name} - {self.serial_number}"
    
    @property
    def is_expired(self):
        if self.expiry_date:
            return self.expiry_date < date.today()
        return False
    
    @property
    def days_until_expiry(self):
        if self.expiry_date:
            return (self.expiry_date - date.today()).days
        return None