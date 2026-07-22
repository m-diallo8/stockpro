from django.contrib import admin
from .models import ReportTemplate, SavedReport

@admin.register(ReportTemplate)
class ReportTemplateAdmin(admin.ModelAdmin):
    list_display = ['name', 'model_name', 'chart_type', 'is_public', 'schedule']
    list_filter = ['is_public', 'schedule']

@admin.register(SavedReport)
class SavedReportAdmin(admin.ModelAdmin):
    list_display = ['name', 'template', 'created_at']