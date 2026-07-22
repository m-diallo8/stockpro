"""
Models for notification system.
"""
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.conf import settings


class Notification(models.Model):
    """
    Notification model for in-app alerts.
    """
    class NotificationType(models.TextChoices):
        INFO = 'INFO', _('Information')
        SUCCESS = 'SUCCESS', _('Succès')
        WARNING = 'WARNING', _('Avertissement')
        DANGER = 'DANGER', _('Alerte')
    
    class Category(models.TextChoices):
        STOCK = 'STOCK', _('Stock')
        SALE = 'SALE', _('Vente')
        PURCHASE = 'PURCHASE', _('Achat')
        INVOICE = 'INVOICE', _('Facture')
        PAYMENT = 'PAYMENT', _('Paiement')
        SYSTEM = 'SYSTEM', _('Système')
        ACCOUNTING = 'ACCOUNTING', _('Comptabilité')
    
    # Destinataire
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notifications',
        verbose_name=_("Utilisateur")
    )
    
    # Content
    title = models.CharField(_("Titre"), max_length=200)
    message = models.TextField(_("Message"))
    notification_type = models.CharField(
        _("Type"),
        max_length=20,
        choices=NotificationType.choices,
        default=NotificationType.INFO
    )
    category = models.CharField(
        _("Catégorie"),
        max_length=20,
        choices=Category.choices,
        default=Category.SYSTEM
    )
    
    # Link (optional)
    link = models.CharField(_("Lien"), max_length=500, blank=True, null=True)
    
    # Read status
    is_read = models.BooleanField(_("Lu"), default=False)
    read_at = models.DateTimeField(_("Lu le"), blank=True, null=True)
    
    # Dates
    created_at = models.DateTimeField(_("Date de création"), auto_now_add=True)
    
    class Meta:
        verbose_name = _("Notification")
        verbose_name_plural = _("Notifications")
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.get_notification_type_display()}: {self.title}"
    
    @classmethod
    def create_notification(cls, user, title, message, notification_type='INFO', category='SYSTEM', link=None):
        """Helper to create a notification."""
        return cls.objects.create(
            user=user,
            title=title,
            message=message,
            notification_type=notification_type,
            category=category,
            link=link
        )
    
    @classmethod
    def get_unread_count(cls, user):
        """Get unread notification count for a user."""
        return cls.objects.filter(user=user, is_read=False).count()