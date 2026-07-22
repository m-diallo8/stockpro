from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import BaseModel
from decimal import Decimal

class Asset(BaseModel):
    METHOD = [('STRAIGHT_LINE','Linéaire'),('DECLINING','Dégressif'),('UNITS','Unités production')]
    STATUS = [('ACTIVE','En service'),('MAINTENANCE','En maintenance'),('DISPOSED','Cédé'),('RETIRED','Retiré')]
    name = models.CharField(_('Nom'), max_length=200)
    code = models.CharField(_('Code'), max_length=50, unique=True, blank=True)
    category = models.CharField(_('Catégorie'), max_length=100)
    purchase_date = models.DateField(_('Date acquisition'))
    purchase_price = models.DecimalField(_('Prix acquisition'), max_digits=15, decimal_places=2)
    residual_value = models.DecimalField(_('Valeur résiduelle'), max_digits=15, decimal_places=2, default=0)
    useful_life = models.IntegerField(_('Durée vie (années)'), default=5)
    depreciation_method = models.CharField(max_length=20, choices=METHOD, default='STRAIGHT_LINE')
    depreciation_rate = models.DecimalField(_('Taux amortissement (%)'), max_digits=5, decimal_places=2, default=20)
    accumulated_depreciation = models.DecimalField(_('Amortissement cumulé'), max_digits=15, decimal_places=2, default=0)
    net_book_value = models.DecimalField(_('Valeur nette comptable'), max_digits=15, decimal_places=2, default=0)
    status = models.CharField(max_length=20, choices=STATUS, default='ACTIVE')
    location = models.CharField(_('Emplacement'), max_length=200, blank=True)
    notes = models.TextField(blank=True)
    class Meta:
        verbose_name = _('Immobilisation')
        verbose_name_plural = _('Immobilisations')
    def save(self, *args, **kwargs):
        if not self.code:
            import uuid
            self.code = f'AST-{uuid.uuid4().hex[:6].upper()}'
        self.net_book_value = self.purchase_price - self.accumulated_depreciation
        super().save(*args, **kwargs)
    def calculate_annual_depreciation(self):
        if self.depreciation_method == 'STRAIGHT_LINE':
            return (self.purchase_price - self.residual_value) / Decimal(self.useful_life)
        elif self.depreciation_method == 'DECLINING':
            return self.net_book_value * (self.depreciation_rate / Decimal('100'))
        return 0

class AssetDepreciation(BaseModel):
    asset = models.ForeignKey(Asset, on_delete=models.CASCADE, related_name='depreciations')
    fiscal_year = models.IntegerField(_('Année fiscale'))
    period = models.CharField(_('Période'), max_length=10)
    amount = models.DecimalField(_('Montant'), max_digits=15, decimal_places=2)
    accumulated = models.DecimalField(_('Cumulé'), max_digits=15, decimal_places=2)
    class Meta:
        verbose_name = _('Amortissement')
        verbose_name_plural = _('Amortissements')
