from django.db import models
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
from apps.core.models import BaseModel

class Ticket(BaseModel):
    PRIORITY = [('LOW','Basse'),('MEDIUM','Moyenne'),('HIGH','Haute'),('URGENT','Urgente')]
    STATUS = [('OPEN','Ouvert'),('IN_PROGRESS','En cours'),('WAITING','En attente client'),('RESOLVED','Résolu'),('CLOSED','Fermé')]
    customer = models.ForeignKey('customers.Customer', on_delete=models.PROTECT, related_name='tickets')
    subject = models.CharField(_('Sujet'), max_length=200)
    description = models.TextField(_('Description'))
    priority = models.CharField(max_length=10, choices=PRIORITY, default='MEDIUM')
    status = models.CharField(max_length=15, choices=STATUS, default='OPEN')
    assigned_to = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, related_name='assigned_tickets')
    category = models.CharField(_('Catégorie'), max_length=50, blank=True)
    sla_deadline = models.DateTimeField(_('Échéance SLA'), null=True, blank=True)
    resolution = models.TextField(_('Résolution'), blank=True)
    satisfaction_score = models.IntegerField(_('Satisfaction'), null=True, blank=True, choices=[(1,'😞'),(2,'😐'),(3,'🙂'),(4,'😊'),(5,'😍')])
    class Meta:
        verbose_name = _('Ticket')
        verbose_name_plural = _('Tickets')
    def save(self, *args, **kwargs):
        if not self.sla_deadline:
            hours = {'LOW': 48, 'MEDIUM': 24, 'HIGH': 8, 'URGENT': 4}
            self.sla_deadline = timezone.now() + timezone.timedelta(hours=hours.get(self.priority, 24))
        super().save(*args, **kwargs)

class TicketReply(BaseModel):
    ticket = models.ForeignKey(Ticket, on_delete=models.CASCADE, related_name='replies')
    author = models.ForeignKey('accounts.User', on_delete=models.PROTECT)
    content = models.TextField(_('Contenu'))
    is_internal = models.BooleanField(_('Note interne'), default=False)
    class Meta:
        verbose_name = _('Réponse')
        verbose_name_plural = _('Réponses')

class KnowledgeArticle(BaseModel):
    title = models.CharField(_('Titre'), max_length=200)
    content = models.TextField(_('Contenu'))
    category = models.CharField(_('Catégorie'), max_length=50)
    tags = models.CharField(_('Tags'), max_length=200, blank=True)
    is_published = models.BooleanField(_('Publié'), default=True)
    views = models.IntegerField(_('Vues'), default=0)
    class Meta:
        verbose_name = _('Article')
        verbose_name_plural = _('Base de connaissances')
