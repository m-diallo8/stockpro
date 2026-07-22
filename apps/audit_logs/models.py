from django.db import models
from django.conf import settings
from django.utils.translation import gettext_lazy as _

class AuditLog(models.Model):
    ACTION_TYPES = [('CREATE','Creation'),('UPDATE','Modification'),('DELETE','Suppression'),('LOGIN','Connexion'),('LOGOUT','Deconnexion'),('LOGIN_FAILED','Echec connexion'),('EXPORT','Export'),('IMPORT','Import'),('VIEW','Consultation'),('PAYMENT','Paiement'),('BACKUP','Sauvegarde'),('RESTORE','Restauration'),('BLOCK_IP','Blocage IP')]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='audit_logs')
    action = models.CharField(_('Action'), max_length=20, choices=ACTION_TYPES)
    model_name = models.CharField(_('Modele'), max_length=100, blank=True, null=True)
    object_id = models.CharField(_('ID Objet'), max_length=50, blank=True, null=True)
    object_repr = models.CharField(_('Representation'), max_length=200, blank=True, null=True)
    changes = models.JSONField(_('Modifications'), blank=True, null=True)
    ip_address = models.GenericIPAddressField(_('Adresse IP'), blank=True, null=True)
    user_agent = models.TextField(_('User Agent'), blank=True, null=True)
    url = models.URLField(_('URL'), max_length=500, blank=True, null=True)
    method = models.CharField(_('Methode HTTP'), max_length=10, blank=True, null=True)
    status_code = models.IntegerField(_('Code statut'), blank=True, null=True)
    extra_data = models.JSONField(_('Donnees supplementaires'), blank=True, null=True)
    created_at = models.DateTimeField(_('Date'), auto_now_add=True)
    class Meta:
        verbose_name = _('Journal d\'audit')
        verbose_name_plural = _('Journaux d\'audit')
        ordering = ['-created_at']
    def __str__(self): return f'{self.user} - {self.get_action_display()}'
    @classmethod
    def log(cls, user, action, **kwargs):
        return cls.objects.create(user=user, action=action, **kwargs)
