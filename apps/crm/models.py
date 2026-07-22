"""
Models for CRM (Customer Relationship Management).
"""
from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import BaseModel
from apps.customers.models import Customer


class Contact(models.Model):
    """
    Contact person within a customer company.
    """
    customer = models.ForeignKey(
        Customer,
        on_delete=models.CASCADE,
        related_name='contacts',
        verbose_name=_("Client")
    )
    first_name = models.CharField(_("Prénom"), max_length=100)
    last_name = models.CharField(_("Nom"), max_length=100)
    position = models.CharField(_("Poste"), max_length=200, blank=True, null=True)
    email = models.EmailField(_("Email"), blank=True, null=True)
    phone = models.CharField(_("Téléphone"), max_length=30, blank=True, null=True)
    phone2 = models.CharField(_("Téléphone 2"), max_length=30, blank=True, null=True)
    is_primary = models.BooleanField(_("Contact principal"), default=False)
    notes = models.TextField(_("Notes"), blank=True, null=True)
    
    created_at = models.DateTimeField(_("Date de création"), auto_now_add=True)
    updated_at = models.DateTimeField(_("Date de modification"), auto_now=True)
    
    class Meta:
        verbose_name = _("Contact")
        verbose_name_plural = _("Contacts")
        ordering = ['last_name', 'first_name']
    
    def __str__(self):
        return f"{self.first_name} {self.last_name} - {self.customer.company_name or self.customer.full_name}"


class Opportunity(BaseModel):
    """
    Sales opportunity / Opportunité commerciale.
    """
    class Stage(models.TextChoices):
        PROSPECTING = 'PROSPECTING', _('Prospection')
        QUALIFICATION = 'QUALIFICATION', _('Qualification')
        PROPOSAL = 'PROPOSAL', _('Proposition')
        NEGOTIATION = 'NEGOTIATION', _('Négociation')
        CLOSED_WON = 'CLOSED_WON', _('Gagnée')
        CLOSED_LOST = 'CLOSED_LOST', _('Perdue')
    
    customer = models.ForeignKey(
        Customer,
        on_delete=models.CASCADE,
        related_name='opportunities',
        verbose_name=_("Client")
    )
    contact = models.ForeignKey(
        Contact,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='opportunities',
        verbose_name=_("Contact")
    )
    title = models.CharField(_("Titre"), max_length=200)
    description = models.TextField(_("Description"), blank=True, null=True)
    stage = models.CharField(
        _("Étape"),
        max_length=20,
        choices=Stage.choices,
        default=Stage.PROSPECTING
    )
    amount = models.DecimalField(_("Montant estimé"), max_digits=15, decimal_places=2, default=0)
    probability = models.IntegerField(_("Probabilité (%)"), default=0)
    expected_close_date = models.DateField(_("Date de clôture prévue"), blank=True, null=True)
    closed_date = models.DateField(_("Date de clôture"), blank=True, null=True)
    
    # Assignation
    assigned_to = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='opportunities',
        verbose_name=_("Assigné à")
    )
    
    class Meta:
        verbose_name = _("Opportunité")
        verbose_name_plural = _("Opportunités")
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.title} - {self.customer.full_name} ({self.get_stage_display()})"


class Activity(BaseModel):
    """
    Activity / Activité (rendez-vous, appel, email, etc.).
    """
    class ActivityType(models.TextChoices):
        CALL = 'CALL', _('Appel')
        MEETING = 'MEETING', _('Rendez-vous')
        EMAIL = 'EMAIL', _('Email')
        TASK = 'TASK', _('Tâche')
        NOTE = 'NOTE', _('Note')
    
    class Status(models.TextChoices):
        PLANNED = 'PLANNED', _('Planifiée')
        COMPLETED = 'COMPLETED', _('Terminée')
        CANCELLED = 'CANCELLED', _('Annulée')
    
    customer = models.ForeignKey(
        Customer,
        on_delete=models.CASCADE,
        related_name='activities',
        verbose_name=_("Client")
    )
    opportunity = models.ForeignKey(
        Opportunity,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='activities',
        verbose_name=_("Opportunité")
    )
    contact = models.ForeignKey(
        Contact,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='activities',
        verbose_name=_("Contact")
    )
    activity_type = models.CharField(_("Type"), max_length=20, choices=ActivityType.choices)
    status = models.CharField(_("Statut"), max_length=20, choices=Status.choices, default=Status.PLANNED)
    subject = models.CharField(_("Sujet"), max_length=200)
    description = models.TextField(_("Description"), blank=True, null=True)
    
    # Dates
    due_date = models.DateTimeField(_("Date prévue"), blank=True, null=True)
    completed_date = models.DateTimeField(_("Date de réalisation"), blank=True, null=True)
    
    # Assignation
    assigned_to = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='crm_activities',
        verbose_name=_("Assigné à")
    )
    
    class Meta:
        verbose_name = _("Activité")
        verbose_name_plural = _("Activités")
        ordering = ['-due_date', '-created_at']
    
    def __str__(self):
        return f"{self.get_activity_type_display()}: {self.subject}"