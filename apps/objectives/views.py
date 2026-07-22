from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import SalesTarget

@login_required
def target_list(request):
    targets = SalesTarget.objects.filter(user=request.user)
    return render(request, 'objectives/target_list.html', {'title': 'Objectifs', 'targets': targets})

@login_required
def target_create(request):
    if request.method == 'POST':
        target = SalesTarget(
            user=request.user,
            name=request.POST.get('name'),
            target_type=request.POST.get('target_type'),
            target_amount=request.POST.get('target_amount'),
            period=request.POST.get('period'),
            start_date=request.POST.get('start_date'),
            end_date=request.POST.get('end_date'),
            commission_rate=request.POST.get('commission_rate', 0),
            bonus_amount=request.POST.get('bonus_amount', 0),
            created_by=request.user
        )
        target.save()
        messages.success(request, 'Objectif créé !')
        return redirect('objectives:list')
    return render(request, 'objectives/target_form.html', {'title': 'Nouvel Objectif'})