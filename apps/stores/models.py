"""Module Multi-Boutiques / Points de Vente"""
from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import BaseModel
from apps.inventory.models import Warehouse


class Store(BaseModel):
    """Point de vente / Boutique"""
    name = models.CharField(_("Nom"), max_length=200)
    code = models.CharField(_("Code"), max_length=20, unique=True)
    warehouse = models.OneToOneField(
        Warehouse, on_delete=models.PROTECT, 
        related_name='store', verbose_name=_("Entrepôt")
    )
    address = models.TextField(_("Adresse"), blank=True)
    city = models.CharField(_("Ville"), max_length=100, blank=True)
    phone = models.CharField(_("Téléphone"), max_length=30, blank=True)
    email = models.EmailField(_("Email"), blank=True)
    manager = models.ForeignKey(
        'accounts.User', on_delete=models.SET_NULL, 
        null=True, related_name='managed_store'
    )
    is_active = models.BooleanField(_("Actif"), default=True)
    opening_time = models.TimeField(_("Heure ouverture"), null=True, blank=True)
    closing_time = models.TimeField(_("Heure fermeture"), null=True, blank=True)
    
    class Meta:
        verbose_name = _("Boutique")
        verbose_name_plural = _("Boutiques")
    
    def __str__(self):
        return self.name


class StoreTransfer(BaseModel):
    """Transfert inter-boutiques"""
    from_store = models.ForeignKey(
        Store, on_delete=models.PROTECT, related_name='transfers_out'
    )
    to_store = models.ForeignKey(
        Store, on_delete=models.PROTECT, related_name='transfers_in'
    )
    product = models.ForeignKey(
        'products.Product', on_delete=models.PROTECT
    )
    quantity = models.IntegerField(_("Quantité"))
    status = models.CharField(
        max_length=20,
        choices=[
            ('PENDING', 'En attente'),
            ('APPROVED', 'Approuvé'),
            ('COMPLETED', 'Terminé'),
            ('CANCELLED', 'Annulé')
        ],
        default='PENDING'
    )
    notes = models.TextField(blank=True)
    
    class Meta:
        verbose_name = _("Transfert")
        verbose_name_plural = _("Transferts")