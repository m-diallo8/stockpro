from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Asset, AssetDepreciation

@login_required
def asset_list(request):
    assets = Asset.objects.all()
    return render(request, 'assets/asset_list.html', {'title': 'Immobilisations', 'assets': assets})

@login_required
def asset_create(request):
    if request.method == 'POST':
        asset = Asset(
            name=request.POST.get('name'),
            category=request.POST.get('category'),
            purchase_date=request.POST.get('purchase_date'),
            purchase_price=request.POST.get('purchase_price'),
            residual_value=request.POST.get('residual_value', 0),
            useful_life=request.POST.get('useful_life', 5),
            depreciation_method=request.POST.get('depreciation_method', 'STRAIGHT_LINE'),
            depreciation_rate=request.POST.get('depreciation_rate', 20),
            location=request.POST.get('location', ''),
            created_by=request.user
        )
        asset.save()
        messages.success(request, 'Immobilisation créée avec succès !')
        return redirect('assets:list')
    return render(request, 'assets/asset_form.html', {'title': 'Nouvelle Immobilisation'})