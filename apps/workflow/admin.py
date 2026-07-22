from django.contrib import admin
from .models import Workflow, WorkflowStep, WorkflowInstance, AutomationRule

class WorkflowStepInline(admin.TabularInline):
    model = WorkflowStep
    extra = 1

@admin.register(Workflow)
class WorkflowAdmin(admin.ModelAdmin):
    list_display = ['name', 'target_model', 'is_active']
    inlines = [WorkflowStepInline]

@admin.register(WorkflowInstance)
class WorkflowInstanceAdmin(admin.ModelAdmin):
    list_display = ['workflow', 'object_id', 'current_step', 'status', 'submitted_by', 'created_at']
    list_filter = ['status']

@admin.register(AutomationRule)
class AutomationRuleAdmin(admin.ModelAdmin):
    list_display = ['name', 'trigger', 'action', 'is_active', 'last_run']
    list_filter = ['is_active', 'trigger']