"""
Views for inventory management.
"""
from django.db import models
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum, Q
from django.utils.translation import gettext_lazy as _
from django.utils import timezone

from .models import Warehouse, StockItem, StockMovement
from .forms import (
    WarehouseForm,
    StockEntryForm,
    StockExitForm,
    StockTransferForm,
    StockAdjustmentForm,
)
from apps.products.models import Product


# ============================================
# WAREHOUSE VIEWS
# ============================================

@login_required
def warehouse_list(request):
    """Display list of warehouses."""
    warehouses = Warehouse.objects.all()
    
    context = {
        'title': 'Entrepôts',
        'warehouses': warehouses,
    }
    return render(request, 'inventory/warehouse_list.html', context)


@login_required
def warehouse_create(request):
    """Create a new warehouse."""
    if request.method == 'POST':
        form = WarehouseForm(request.POST)
        if form.is_valid():
            warehouse = form.save(commit=False)
            warehouse.created_by = request.user
            warehouse.save()
            messages.success(request, _('Entrepôt créé avec succès !'))
            return redirect('inventory:warehouse_list')
    else:
        form = WarehouseForm()
    
    context = {
        'title': 'Nouvel Entrepôt',
        'form': form,
        'is_edit': False,
    }
    return render(request, 'inventory/warehouse_form.html', context)


@login_required
def warehouse_edit(request, pk):
    """Edit an existing warehouse."""
    warehouse = get_object_or_404(Warehouse, pk=pk)
    
    if request.method == 'POST':
        form = WarehouseForm(request.POST, instance=warehouse)
        if form.is_valid():
            warehouse = form.save(commit=False)
            warehouse.updated_by = request.user
            warehouse.save()
            messages.success(request, _('Entrepôt modifié avec succès !'))
            return redirect('inventory:warehouse_list')
    else:
        form = WarehouseForm(instance=warehouse)
    
    context = {
        'title': f'Modifier : {warehouse.name}',
        'form': form,
        'warehouse': warehouse,
        'is_edit': True,
    }
    return render(request, 'inventory/warehouse_form.html', context)


# ============================================
# STOCK STATE VIEWS
# ============================================

@login_required
def stock_list(request):
    """
    Display current stock status across all warehouses.
    """
    search = request.GET.get('search', '')
    warehouse_id = request.GET.get('warehouse', '')
    stock_filter = request.GET.get('stock', '')
    
    stock_items = StockItem.objects.select_related('product', 'warehouse').all()
    
    if search:
        stock_items = stock_items.filter(
            Q(product__name__icontains=search) |
            Q(product__sku__icontains=search) |
            Q(product__barcode__icontains=search)
        )
    
    if warehouse_id:
        stock_items = stock_items.filter(warehouse_id=warehouse_id)
    
    if stock_filter == 'low':
        stock_items = stock_items.filter(quantity__lte=models.F('min_quantity'), quantity__gt=0)
    elif stock_filter == 'out':
        stock_items = stock_items.filter(quantity=0)
    elif stock_filter == 'ok':
        stock_items = stock_items.filter(quantity__gt=models.F('min_quantity'))
    
    warehouses = Warehouse.objects.filter(is_active=True)
    
    # Calculate totals
    total_quantity = stock_items.aggregate(total=Sum('quantity'))['total'] or 0
    
    context = {
        'title': 'État du Stock',
        'stock_items': stock_items,
        'warehouses': warehouses,
        'search': search,
        'selected_warehouse': warehouse_id,
        'selected_stock': stock_filter,
        'total_quantity': total_quantity,
        'total_items': stock_items.count(),
    }
    return render(request, 'inventory/stock_list.html', context)


# ============================================
# STOCK ENTRY VIEWS
# ============================================

@login_required
def stock_entry(request):
    """
    Record a stock entry (incoming stock).
    """
    if request.method == 'POST':
        form = StockEntryForm(request.POST)
        if form.is_valid():
            movement = form.save(commit=False)
            movement.movement_type = StockMovement.MovementType.IN
            movement.created_by = request.user
            movement.save()
            messages.success(request, _(f'Entrée de stock enregistrée : {movement.product.name} x{movement.quantity}'))
            return redirect('inventory:stock_list')
        else:
            messages.error(request, _('Veuillez corriger les erreurs.'))
    else:
        form = StockEntryForm()
    
    context = {
        'title': 'Entrée de Stock',
        'form': form,
    }
    return render(request, 'inventory/stock_entry.html', context)


# ============================================
# STOCK EXIT VIEWS
# ============================================

@login_required
def stock_exit(request):
    """
    Record a stock exit (outgoing stock).
    """
    if request.method == 'POST':
        form = StockExitForm(request.POST)
        if form.is_valid():
            movement = form.save(commit=False)
            movement.movement_type = StockMovement.MovementType.OUT
            movement.created_by = request.user
            movement.save()
            messages.success(request, _(f'Sortie de stock enregistrée : {movement.product.name} x{movement.quantity}'))
            return redirect('inventory:stock_list')
        else:
            messages.error(request, _('Veuillez corriger les erreurs.'))
    else:
        form = StockExitForm()
    
    context = {
        'title': 'Sortie de Stock',
        'form': form,
    }
    return render(request, 'inventory/stock_exit.html', context)


# ============================================
# STOCK TRANSFER VIEWS
# ============================================

@login_required
def stock_transfer(request):
    """
    Transfer stock between warehouses.
    """
    if request.method == 'POST':
        form = StockTransferForm(request.POST)
        if form.is_valid():
            movement = form.save(commit=False)
            movement.movement_type = StockMovement.MovementType.TRANSFER
            movement.created_by = request.user
            movement.save()
            messages.success(request, _(f'Transfert effectué : {movement.product.name} x{movement.quantity}'))
            return redirect('inventory:stock_list')
        else:
            messages.error(request, _('Veuillez corriger les erreurs.'))
    else:
        form = StockTransferForm()
    
    context = {
        'title': 'Transfert de Stock',
        'form': form,
    }
    return render(request, 'inventory/stock_transfer.html', context)


# ============================================
# STOCK ADJUSTMENT VIEWS
# ============================================

@login_required
def stock_adjustment(request):
    """
    Adjust stock after inventory count.
    """
    if request.method == 'POST':
        form = StockAdjustmentForm(request.POST)
        if form.is_valid():
            movement = form.save(commit=False)
            movement.movement_type = StockMovement.MovementType.ADJUSTMENT
            movement.created_by = request.user
            movement.save()
            messages.success(request, _(f'Ajustement effectué : {movement.product.name} → {movement.quantity}'))
            return redirect('inventory:stock_list')
        else:
            messages.error(request, _('Veuillez corriger les erreurs.'))
    else:
        form = StockAdjustmentForm()
    
    context = {
        'title': 'Ajustement de Stock',
        'form': form,
    }
    return render(request, 'inventory/stock_adjustment.html', context)


# ============================================
# STOCK MOVEMENT HISTORY
# ============================================

@login_required
def movement_list(request):
    """
    Display history of all stock movements.
    """
    movements = StockMovement.objects.select_related(
        'product', 'warehouse', 'destination_warehouse'
    ).all()[:100]
    
    context = {
        'title': 'Mouvements de Stock',
        'movements': movements,
    }
    return render(request, 'inventory/movement_list.html', context)


# ============================================
# STOCK VALUATION
# ============================================

@login_required
def stock_valuation(request):
    """
    Display stock valuation.
    """
    stock_items = StockItem.objects.select_related('product', 'warehouse').filter(quantity__gt=0)
    
    total_value = sum(item.stock_value for item in stock_items)
    
    context = {
        'title': 'Valorisation du Stock',
        'stock_items': stock_items,
        'total_value': total_value,
        'total_items': stock_items.count(),
    }
    return render(request, 'inventory/stock_valuation.html', context)