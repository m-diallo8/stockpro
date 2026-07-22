from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Workflow, WorkflowInstance, AutomationRule

@login_required
def workflow_list(request):
    workflows = Workflow.objects.filter(is_active=True)
    instances = WorkflowInstance.objects.filter(submitted_by=request.user)[:20]
    return render(request, 'workflow/workflow_list.html', {
        'title': 'Workflows', 'workflows': workflows, 'instances': instances
    })

@login_required
def rule_list(request):
    rules = AutomationRule.objects.filter(is_active=True)
    return render(request, 'workflow/rule_list.html', {'title': 'Règles automatiques', 'rules': rules})