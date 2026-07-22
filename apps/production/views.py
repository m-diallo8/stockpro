from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import BOM, BOMItem, ManufacturingOrder

@login_required
def bom_list(request):
    boms = BOM.objects.select_related('product').all()
    return render(request, 'production/bom_list.html', {'title': 'Nomenclatures', 'boms': boms})

@login_required
def mo_list(request):
    orders = ManufacturingOrder.objects.select_related('product').all()[:50]
    return render(request, 'production/mo_list.html', {'title': 'Ordres de fabrication', 'orders': orders})

@login_required
def mo_create(request):
    if request.method == 'POST':
        mo = ManufacturingOrder(
            product_id=request.POST.get('product'),
            bom_id=request.POST.get('bom'),
            quantity=request.POST.get('quantity'),
            start_date=request.POST.get('start_date') or None,
            end_date=request.POST.get('end_date') or None,
            notes=request.POST.get('notes', ''),
            created_by=request.user
        )
        mo.save()
        messages.success(request, 'Ordre de fabrication crée !')
        return redirect('production:mo_list')
    from apps.products.models import Product
    products = Product.objects.filter(status='ACTIVE')
    boms = BOM.objects.all()
    return render(request, 'production/mo_form.html', {'title': 'Nouvel Ordre', 'products': products, 'boms': boms})

@login_required
def mo_detail(request, pk):
    mo = get_object_or_404(ManufacturingOrder, pk=pk)
    return render(request, 'production/mo_detail.html', {'title': f'OF-{mo.pk}', 'mo': mo})
