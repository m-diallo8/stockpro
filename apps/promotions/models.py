"""
Models for promotions and special offers.
"""
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from apps.core.models import BaseModel
from apps.products.models import Product, Category


class Promotion(BaseModel):
    """Promotion / Offre spéciale."""
    
    DISCOUNT_TYPES = [
        ('PERCENTAGE', _('Pourcentage (%)')),
        ('FIXED', _('Montant fixe (FCFA)')),
        ('BUY_X_GET_Y', _('Achetez X, obtenez Y')),
    ]
    
    name = models.CharField(_("Nom"), max_length=200)
    description = models.TextField(_("Description"), blank=True, null=True)
    discount_type = models.CharField(_("Type de remise"), max_length=20, choices=DISCOUNT_TYPES)
    discount_value = models.DecimalField(_("Valeur"), max_digits=15, decimal_places=2)
    
    # Conditions
    min_purchase_amount = models.DecimalField(_("Achat minimum"), max_digits=15, decimal_places=2, default=0)
    max_discount_amount = models.DecimalField(_("Remise maximale"), max_digits=15, decimal_places=2, default=0)
    
    # Buy X Get Y
    buy_quantity = models.IntegerField(_("Quantité achetée"), default=0)
    get_quantity = models.IntegerField(_("Quantité offerte"), default=0)
    
    # Dates
    start_date = models.DateTimeField(_("Date de début"))
    end_date = models.DateTimeField(_("Date de fin"))
    
    # Cible
    is_active = models.BooleanField(_("Active"), default=True)
    applies_to = models.CharField(_("S'applique à"), max_length=20, 
        choices=[('ALL', 'Tous'), ('PRODUCTS', 'Produits spécifiques'), ('CATEGORIES', 'Catégories')],
        default='ALL')
    
    products = models.ManyToManyField(Product, blank=True, verbose_name=_("Produits"))
    categories = models.ManyToManyField(Category, blank=True, verbose_name=_("Catégories"))
    
    # Code promo
    promo_code = models.CharField(_("Code promo"), max_length=50, unique=True, blank=True, null=True)
    usage_limit = models.IntegerField(_("Limite d'utilisation"), default=0)
    used_count = models.IntegerField(_("Utilisé"), default=0)
    
    class Meta:
        verbose_name = _("Promotion")
        verbose_name_plural = _("Promotions")
    
    def __str__(self):
        return self.name
    
    @property
    def is_valid(self):
        now = timezone.now()
        return self.is_active and self.start_date <= now <= self.end_date
    
    @property
    def remaining_uses(self):
        if self.usage_limit == 0:
            return None  # Illimité
        return self.usage_limit - self.used_count
    
    def apply_discount(self, amount, product=None, quantity=1):
        """Calculer la remise pour un montant donné."""
        if not self.is_valid:
            return 0
        
        if self.remaining_uses is not None and self.remaining_uses <= 0:
            return 0
        
        if amount < self.min_purchase_amount:
            return 0
        
        discount = 0
        
        if self.discount_type == 'PERCENTAGE':
            discount = amount * (self.discount_value / 100)
        elif self.discount_type == 'FIXED':
            discount = self.discount_value
        elif self.discount_type == 'BUY_X_GET_Y':
            if quantity >= self.buy_quantity + self.get_quantity:
                free_items = (quantity // (self.buy_quantity + self.get_quantity)) * self.get_quantity
                discount = (amount / quantity) * free_items if quantity > 0 else 0
        
        if self.max_discount_amount > 0:
            discount = min(discount, self.max_discount_amount)
        
        return discount


class Coupon(models.Model):
    """Coupon de réduction."""
    
    code = models.CharField(_("Code"), max_length=50, unique=True)
    promotion = models.ForeignKey(Promotion, on_delete=models.CASCADE, related_name='coupons')
    is_used = models.BooleanField(_("Utilisé"), default=False)
    used_at = models.DateTimeField(_("Utilisé le"), null=True, blank=True)
    used_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = _("Coupon")
        verbose_name_plural = _("Coupons")
    
    def __str__(self):
        return self.code