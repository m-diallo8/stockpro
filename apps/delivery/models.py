from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import BaseModel

class DeliveryZone(BaseModel):
    name = models.CharField(_('Zone'), max_length=100)
    fee = models.DecimalField(_('Frais'), max_digits=10, decimal_places=2)
    estimated_days = models.IntegerField(_('Jours estimés'), default=1)
    is_active = models.BooleanField(default=True)
    def __str__(self): return f'{self.name} - {self.fee} FCFA'

class Delivery(BaseModel):
    STATUS = [('PREPARING','En préparation'),('READY','Prête'),('IN_TRANSIT','En cours'),('DELIVERED','Livrée'),('FAILED','Échouée'),('RETURNED','Retournée')]
    sale = models.ForeignKey('sales.Sale', on_delete=models.PROTECT, related_name='deliveries')
    zone = models.ForeignKey(DeliveryZone, on_delete=models.PROTECT, null=True)
    address = models.TextField(_('Adresse livraison'))
    contact_name = models.CharField(_('Contact'), max_length=100)
    contact_phone = models.CharField(_('Téléphone'), max_length=30)
    status = models.CharField(max_length=20, choices=STATUS, default='PREPARING')
    tracking_number = models.CharField(_('N° suivi'), max_length=50, unique=True, blank=True)
    driver_name = models.CharField(_('Livreur'), max_length=100, blank=True)
    scheduled_date = models.DateField(_('Date prévue'), null=True, blank=True)
    delivered_date = models.DateTimeField(_('Date livraison'), null=True, blank=True)
    notes = models.TextField(blank=True)
    class Meta:
        verbose_name = _('Livraison')
        verbose_name_plural = _('Livraisons')
    def save(self, *args, **kwargs):
        if not self.tracking_number:
            import uuid
            self.tracking_number = f'DLV-{uuid.uuid4().hex[:8].upper()}'
        super().save(*args, **kwargs)

class DeliveryTour(BaseModel):
    driver = models.ForeignKey('accounts.User', on_delete=models.PROTECT)
    date = models.DateField(_('Date'))
    deliveries = models.ManyToManyField(Delivery, blank=True)
    status = models.CharField(max_length=20, choices=[('PLANNED','Planifiée'),('IN_PROGRESS','En cours'),('COMPLETED','Terminée')], default='PLANNED')
    notes = models.TextField(blank=True)
    class Meta:
        verbose_name = _('Tournée')
        verbose_name_plural = _('Tournées')
