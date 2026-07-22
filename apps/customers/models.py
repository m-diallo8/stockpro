"""
Models for customer management.
"""
from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import BaseModel


class Customer(BaseModel):
    """
    Customer/Client model.
    """
    class CustomerType(models.TextChoices):
        INDIVIDUAL = 'INDIVIDUAL', _('Particulier')
        COMPANY = 'COMPANY', _('Entreprise')
    
    # Type
    customer_type = models.CharField(_("Type"), max_length=20, choices=CustomerType.choices, default=CustomerType.INDIVIDUAL)
    
    # Identity
    first_name = models.CharField(_("Prénom"), max_length=100, blank=True, null=True)
    last_name = models.CharField(_("Nom"), max_length=100, blank=True, null=True)
    company_name = models.CharField(_("Raison sociale"), max_length=200, blank=True, null=True)
    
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
    
    # Business
    credit_limit = models.DecimalField(_("Plafond de crédit"), max_digits=15, decimal_places=2, default=0)
    current_balance = models.DecimalField(_("Solde actuel"), max_digits=15, decimal_places=2, default=0)
    
    # Loyalty
    loyalty_points = models.IntegerField(_("Points fidélité"), default=0)
    
    # Status
    is_active = models.BooleanField(_("Actif"), default=True)
    
    # Notes
    notes = models.TextField(_("Notes"), blank=True, null=True)
    
    class Meta:
        verbose_name = _("Client")
        verbose_name_plural = _("Clients")
        ordering = ['-created_at']
    
    def __str__(self):
        if self.customer_type == 'COMPANY' and self.company_name:
            return self.company_name
        return f"{self.first_name or ''} {self.last_name or ''}".strip() or f"Client #{self.pk}"
    
    @property
    def full_name(self):
        if self.customer_type == 'COMPANY':
            return self.company_name
        return f"{self.first_name or ''} {self.last_name or ''}".strip()
    
    @property
    def total_purchases(self):
        return self.sales.filter(status__in=['PAID', 'COMPLETED']).aggregate(
            total=models.Sum('total_amount'))['total'] or 0