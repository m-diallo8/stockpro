from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import BaseModel

class ReportTemplate(BaseModel):
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    model_name = models.CharField(max_length=100)
    fields = models.JSONField(default=list)
    filters = models.JSONField(default=dict)
    sorting = models.JSONField(default=dict)
    grouping = models.CharField(max_length=100, blank=True)
    chart_type = models.CharField(max_length=30, blank=True, choices=[('bar','Barres'),('line','Ligne'),('pie','Camembert'),('table','Tableau')])
    is_public = models.BooleanField(default=False)
    schedule = models.CharField(max_length=20, blank=True, choices=[('daily','Quotidien'),('weekly','Hebdomadaire'),('monthly','Mensuel')])

class SavedReport(BaseModel):
    template = models.ForeignKey(ReportTemplate, on_delete=models.CASCADE, related_name='reports')
    name = models.CharField(max_length=200)
    data = models.JSONField()
    file = models.FileField(upload_to='reports/', blank=True)
