from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import BaseModel

class Workflow(BaseModel):
    TARGETS = [('purchase_order','Bon de commande'),('leave','Congé'),('expense','Dépense'),('discount','Remise'),('credit','Crédit client')]
    name = models.CharField(_('Nom'), max_length=200)
    target_model = models.CharField(_('Cible'), max_length=50, choices=TARGETS, unique=True)
    is_active = models.BooleanField(_('Actif'), default=True)
    min_amount = models.DecimalField(_('Montant minimum déclencheur'), max_digits=15, decimal_places=2, default=0)
    def __str__(self): return self.name

class WorkflowStep(BaseModel):
    APPROVAL_TYPES = [('ANY','N\'importe lequel'),('ALL','Tous'),('MAJORITY','Majorité')]
    workflow = models.ForeignKey(Workflow, on_delete=models.CASCADE, related_name='steps')
    name = models.CharField(_('Nom'), max_length=200)
    order = models.IntegerField(_('Ordre'))
    approvers = models.ManyToManyField('accounts.User', related_name='approval_steps')
    approval_type = models.CharField(max_length=10, choices=APPROVAL_TYPES, default='ANY')
    can_skip = models.BooleanField(_('Peut être ignoré'), default=False)
    auto_approve_after_hours = models.IntegerField(_('Approbation auto après (heures)'), default=0)
    class Meta:
        ordering = ['order']

class WorkflowInstance(BaseModel):
    STATUS = [('PENDING','En attente'),('APPROVED','Approuvé'),('REJECTED','Refusé'),('CANCELLED','Annulé')]
    workflow = models.ForeignKey(Workflow, on_delete=models.PROTECT)
    object_id = models.IntegerField(_('ID Objet'))
    current_step = models.ForeignKey(WorkflowStep, on_delete=models.PROTECT, null=True)
    status = models.CharField(max_length=15, choices=STATUS, default='PENDING')
    submitted_by = models.ForeignKey('accounts.User', on_delete=models.PROTECT, related_name='submitted_workflows')
    class Meta:
        verbose_name = _('Workflow en cours')
        verbose_name_plural = _('Workflows en cours')

class AutomationRule(BaseModel):
    TRIGGERS = [('stock_low','Stock faible'),('invoice_overdue','Facture impayée'),('payment_received','Paiement reçu'),('new_customer','Nouveau client'),('daily','Quotidien'),('weekly','Hebdomadaire')]
    ACTIONS = [('send_email','Envoyer email'),('send_sms','Envoyer SMS'),('create_task','Créer tâche'),('update_status','Mettre à jour statut'),('notify_user','Notifier utilisateur')]
    name = models.CharField(_('Nom'), max_length=200)
    trigger = models.CharField(_('Déclencheur'), max_length=30, choices=TRIGGERS)
    action = models.CharField(_('Action'), max_length=30, choices=ACTIONS)
    config = models.JSONField(_('Configuration'), default=dict)
    is_active = models.BooleanField(_('Active'), default=True)
    last_run = models.DateTimeField(_('Dernière exécution'), null=True, blank=True)
    class Meta:
        verbose_name = _('Règle automatique')
        verbose_name_plural = _('Règles automatiques')
