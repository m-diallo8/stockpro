"""Module Constructeur de Rapports"""
from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import BaseModel

class ReportTemplate(BaseModel):
    """Modèle de rapport"""
    name = models.CharField(_("Nom"), max_length=200)
    description = models.TextField(blank=True)
    model_name = models.CharField(_("Modèle source"), max_length=100)
    fields = models.JSONField(_("Champs"), default=list)
    filters = models.JSONField(_("Filtres"), default=dict)
    sorting = models.JSONField(_("Tri"), default=dict)
    grouping = models.CharField(_("Groupement"), max_length=100, blank=True)
    chart_type = models.CharField(_("Type graphique"), max_length=30, blank=True,
        choices=[('bar','Barres'),('line','Ligne'),('pie','Camembert'),('table','Tableau')])
    is_public = models.BooleanField(_("Public"), default=False)
    schedule = models.CharField(_("Planification"), max_length=20, blank=True,
        choices=[('daily','Quotidien'),('weekly','Hebdomadaire'),('monthly','Mensuel')])
    recipients = models.ManyToManyField('accounts.User', blank=True, related_name='report_subscriptions')
    
    class Meta:
        verbose_name = _("Modèle rapport"), verbose_name_plural = _("Modèles rapports")
    
    def generate(self):
        """Générer le rapport"""
        model = apps.get_model(self.model_name)  # type: ignore
        queryset = model.objects.all()
        
        # Appliquer les filtres
        for field, value in self.filters.items():
            if value:
                queryset = queryset.filter(**{field: value})
        
        # Appliquer le tri
        for field, direction in self.sorting.items():
            if direction == 'desc':
                field = f'-{field}'
            queryset = queryset.order_by(field)
        
        return queryset

class SavedReport(BaseModel):
    """Rapport sauvegardé"""
    template = models.ForeignKey(ReportTemplate, on_delete=models.CASCADE, related_name='reports')
    name = models.CharField(_("Nom"), max_length=200)
    data = models.JSONField(_("Données"))
    file = models.FileField(_("Fichier"), upload_to='reports/', blank=True)
    
    class Meta:
        verbose_name = _("Rapport sauvegardé"), verbose_name_plural = _("Rapports sauvegardés")