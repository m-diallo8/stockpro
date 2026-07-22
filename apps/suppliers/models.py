"""
Models for supplier management.
"""
from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import BaseModel


class Supplier(BaseModel):
    """
    Supplier/Fournisseur model.
    """
    # Company info
    company_name = models.CharField(_("Raison sociale"), max_length=200)
    contact_name = models.CharField(_("Nom du contact"), max_length=100, blank=True, null=True)
    
    # Contact
    email = models.EmailField(_("Email"), blank=True, null=True)
    phone = models.CharField(_("Téléphone"), max_length=30, blank=True, null=True)
    phone2 = models.CharField(_("Téléphone 2"), max_length=30, blank=True, null=True)
    
    # Address
    address = models.TextField(_("Adresse"), blank=True, null=True)
    city = models.CharField(_("Ville"), max_length=100, blank=True, null=True)
    country = models.CharField(_("Pays"), max_length=100, default="Mali")
    
    # Tax info
    tax_id = models.CharField(_("Numéro fiscal"), max_length=50, blank=True, null=True)
    registration_number = models.CharField(_("RCCM"), max_length=50, blank=True, null=True)
    
    # Banking
    bank_name = models.CharField(_("Banque"), max_length=100, blank=True, null=True)
    bank_account = models.CharField(_("N° compte bancaire"), max_length=50, blank=True, null=True)
    
    # Business
    payment_terms = models.CharField(_("Conditions de paiement"), max_length=200, blank=True, null=True,
                                     help_text=_("Ex: 30 jours, à la livraison, etc."))
    credit_limit = models.DecimalField(_("Plafond de crédit"), max_digits=15, decimal_places=2, default=0)
    current_balance = models.DecimalField(_("Solde actuel"), max_digits=15, decimal_places=2, default=0)
    
    # Status
    is_active = models.BooleanField(_("Actif"), default=True)
    
    # Notes
    notes = models.TextField(_("Notes"), blank=True, null=True)
    
    class Meta:
        verbose_name = _("Fournisseur")
        verbose_name_plural = _("Fournisseurs")
        ordering = ['company_name']
    
    def __str__(self):
        return self.company_name
    
    @property
    def total_orders(self):
        """Return total number of purchase orders."""
        return self.purchase_orders.count()
    
    @property
    def total_purchases(self):
        """Return total amount of all purchases."""
        from apps.purchases.models import PurchaseOrder
        return self.purchase_orders.filter(
            status__in=['RECEIVED', 'PAID', 'COMPLETED']
        ).aggregate(total=models.Sum('total_amount'))['total'] or 0