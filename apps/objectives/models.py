from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import BaseModel
from decimal import Decimal

class SalesTarget(BaseModel):
    PERIOD = [('DAILY','Journalier'),('WEEKLY','Hebdomadaire'),('MONTHLY','Mensuel'),('QUARTERLY','Trimestriel'),('YEARLY','Annuel')]
    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='sales_targets')
    name = models.CharField(_('Nom'), max_length=200)
    target_type = models.CharField(_('Type'), max_length=10, choices=[('REVENUE','Chiffre affaires'),('UNITS','Unités'),('CUSTOMERS','Clients')])
    target_amount = models.DecimalField(_('Objectif'), max_digits=15, decimal_places=2)
    period = models.CharField(_('Période'), max_length=10, choices=PERIOD)
    start_date = models.DateField(_('Date début'))
    end_date = models.DateField(_('Date fin'))
    achieved = models.DecimalField(_('Réalisé'), max_digits=15, decimal_places=2, default=0)
    commission_rate = models.DecimalField(_('Taux commission (%)'), max_digits=5, decimal_places=2, default=0)
    bonus_threshold = models.DecimalField(_('Seuil bonus (%)'), max_digits=5, decimal_places=2, default=100)
    bonus_amount = models.DecimalField(_('Montant bonus'), max_digits=15, decimal_places=2, default=0)
    class Meta:
        verbose_name = _('Objectif')
        verbose_name_plural = _('Objectifs')
    @property
    def progress_percentage(self):
        if self.target_amount > 0:
            return min(100, round((self.achieved / self.target_amount) * 100, 1))
        return 0
    @property
    def commission_earned(self):
        if self.progress_percentage >= self.bonus_threshold:
            return self.achieved * (self.commission_rate / Decimal('100'))
        return 0

class Leaderboard(BaseModel):
    period = models.CharField(_('Période'), max_length=20)
    rankings = models.JSONField(_('Classements'), default=list)
    class Meta:
        verbose_name = _('Classement')
        verbose_name_plural = _('Classements')
