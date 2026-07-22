"""
Views for CRM module.
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
from django.db import models
from .models import Contact, Opportunity, Activity
from apps.customers.models import Customer


@login_required
def crm_dashboard(request):
    """CRM Dashboard."""
    opportunities = Opportunity.objects.select_related('customer').all()[:10]
    activities = Activity.objects.select_related('customer').filter(
        status='PLANNED'
    ).order_by('due_date')[:10]
    
    # Stats
    total_opportunities = Opportunity.objects.count()
    won_opportunities = Opportunity.objects.filter(stage='CLOSED_WON').count()
    total_pipeline = Opportunity.objects.exclude(
        stage__in=['CLOSED_WON', 'CLOSED_LOST']
    ).aggregate(total=models.Sum('amount'))['total'] or 0
    
    context = {
        'title': 'CRM - Dashboard',
        'opportunities': opportunities,
        'activities': activities,
        'total_opportunities': total_opportunities,
        'won_opportunities': won_opportunities,
        'total_pipeline': total_pipeline,
    }
    return render(request, 'crm/dashboard.html', context)


# ============================================
# CONTACTS
# ============================================

@login_required
def contact_list(request):
    contacts = Contact.objects.select_related('customer').all()
    context = {'title': 'Contacts', 'contacts': contacts}
    return render(request, 'crm/contact_list.html', context)


@login_required
def contact_create(request):
    if request.method == 'POST':
        contact = Contact(
            customer_id=request.POST.get('customer'),
            first_name=request.POST.get('first_name'),
            last_name=request.POST.get('last_name'),
            position=request.POST.get('position', ''),
            email=request.POST.get('email', ''),
            phone=request.POST.get('phone', ''),
            phone2=request.POST.get('phone2', ''),
            notes=request.POST.get('notes', ''),
        )
        contact.save()
        messages.success(request, _('Contact créé avec succès !'))
        return redirect('crm:contact_list')
    
    customers = Customer.objects.filter(is_active=True)
    return render(request, 'crm/contact_form.html', {
        'title': 'Nouveau Contact',
        'customers': customers,
    })


# ============================================
# OPPORTUNITIES
# ============================================

@login_required
def opportunity_list(request):
    opportunities = Opportunity.objects.select_related('customer', 'assigned_to').all()
    context = {'title': 'Opportunités', 'opportunities': opportunities}
    return render(request, 'crm/opportunity_list.html', context)


@login_required
def opportunity_create(request):
    if request.method == 'POST':
        opp = Opportunity(
            customer_id=request.POST.get('customer'),
            title=request.POST.get('title'),
            description=request.POST.get('description', ''),
            stage=request.POST.get('stage', 'PROSPECTING'),
            amount=request.POST.get('amount', 0),
            probability=request.POST.get('probability', 0),
            expected_close_date=request.POST.get('expected_close_date') or None,
            assigned_to_id=request.POST.get('assigned_to') or None,
            created_by=request.user,
        )
        opp.save()
        messages.success(request, _('Opportunité créée avec succès !'))
        return redirect('crm:opportunity_list')
    
    customers = Customer.objects.filter(is_active=True)
    from apps.accounts.models import User
    users = User.objects.filter(is_active=True, role__in=['ADMIN', 'MANAGER', 'SALESPERSON'])
    
    return render(request, 'crm/opportunity_form.html', {
        'title': 'Nouvelle Opportunité',
        'customers': customers,
        'users': users,
    })


@login_required
def opportunity_detail(request, pk):
    opportunity = get_object_or_404(Opportunity.objects.select_related('customer', 'contact', 'assigned_to'), pk=pk)
    activities = opportunity.activities.all()
    
    context = {
        'title': opportunity.title,
        'opportunity': opportunity,
        'activities': activities,
    }
    return render(request, 'crm/opportunity_detail.html', context)


# ============================================
# ACTIVITIES
# ============================================

@login_required
def activity_list(request):
    activities = Activity.objects.select_related('customer').all()
    context = {'title': 'Activités', 'activities': activities}
    return render(request, 'crm/activity_list.html', context)


@login_required
def activity_create(request):
    if request.method == 'POST':
        activity = Activity(
            customer_id=request.POST.get('customer'),
            activity_type=request.POST.get('activity_type'),
            subject=request.POST.get('subject'),
            description=request.POST.get('description', ''),
            due_date=request.POST.get('due_date') or None,
            assigned_to_id=request.POST.get('assigned_to') or None,
            created_by=request.user,
        )
        activity.save()
        messages.success(request, _('Activité créée avec succès !'))
        return redirect('crm:activity_list')
    
    customers = Customer.objects.filter(is_active=True)
    from apps.accounts.models import User
    users = User.objects.filter(is_active=True)
    
    return render(request, 'crm/activity_form.html', {
        'title': 'Nouvelle Activité',
        'customers': customers,
        'users': users,
    })