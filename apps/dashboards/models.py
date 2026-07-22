from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import BaseModel

class CustomDashboard(BaseModel):
    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='dashboards')
    name = models.CharField(_('Nom'), max_length=200)
    is_default = models.BooleanField(_('Par défaut'), default=False)
    layout = models.JSONField(_('Disposition'), default=dict)
    is_public = models.BooleanField(_('Public'), default=False)
    class Meta:
        verbose_name = _('Tableau de bord')
        verbose_name_plural = _('Tableaux de bord')
    def __str__(self): return f'{self.user.username} - {self.name}'

class DashboardWidget(BaseModel):
    WIDGET_TYPES = [('stat_card','Carte statistique'),('chart_bar','Graphique barres'),('chart_line','Graphique ligne'),('chart_pie','Graphique camembert'),('chart_doughnut','Graphique donut'),('table','Tableau'),('list','Liste'),('kpi','Indicateur KPI'),('gauge','Jauge')]
    dashboard = models.ForeignKey(CustomDashboard, on_delete=models.CASCADE, related_name='widgets')
    name = models.CharField(_('Nom'), max_length=200)
    widget_type = models.CharField(_('Type'), max_length=20, choices=WIDGET_TYPES)
    config = models.JSONField(_('Configuration'), default=dict)
    position = models.JSONField(_('Position'), default=dict)
    refresh_interval = models.IntegerField(_('Actualisation (secondes)'), default=0)
    class Meta:
        verbose_name = _('Widget')
        verbose_name_plural = _('Widgets')
