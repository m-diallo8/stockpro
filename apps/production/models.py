from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import BaseModel

class BOM(BaseModel):
    product = models.OneToOneField('products.Product', on_delete=models.CASCADE, related_name='bom')
    name = models.CharField(_('Nom'), max_length=200)
    notes = models.TextField(blank=True)
    def __str__(self): return f'Nomenclature: {self.product.name}'
    @property
    def total_cost(self):
        return sum(item.component.cost_price * item.quantity for item in self.items.all())

class BOMItem(BaseModel):
    bom = models.ForeignKey(BOM, on_delete=models.CASCADE, related_name='items')
    component = models.ForeignKey('products.Product', on_delete=models.PROTECT, related_name='used_in_boms')
    quantity = models.DecimalField(_('Quantité'), max_digits=10, decimal_places=3)
    unit = models.ForeignKey('products.Unit', on_delete=models.PROTECT)
    def __str__(self): return f'{self.component.name} x{self.quantity}'

class ManufacturingOrder(BaseModel):
    STATUS = [('DRAFT','Brouillon'),('CONFIRMED','Confirmé'),('IN_PROGRESS','En cours'),('COMPLETED','Terminé'),('CANCELLED','Annulé')]
    product = models.ForeignKey('products.Product', on_delete=models.PROTECT)
    bom = models.ForeignKey(BOM, on_delete=models.PROTECT)
    quantity = models.IntegerField(_('Quantité à produire'))
    status = models.CharField(max_length=20, choices=STATUS, default='DRAFT')
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    actual_quantity = models.IntegerField(_('Quantité produite'), default=0)
    waste_quantity = models.IntegerField(_('Déchets'), default=0)
    notes = models.TextField(blank=True)
    class Meta:
        verbose_name = _('Ordre fabrication')
        verbose_name_plural = _('Ordres fabrication')
    @property
    def cost_per_unit(self):
        if self.actual_quantity > 0:
            return self.bom.total_cost * self.quantity / self.actual_quantity
        return 0
