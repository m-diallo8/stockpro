"""
Views for purchase management.
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils.translation import gettext_lazy as _
from django.db.models import Sum

from .models import PurchaseOrder, PurchaseItem, PurchasePayment
from .forms import PurchaseOrderForm, PurchaseItemForm, PurchasePaymentForm
from apps.suppliers.models import Supplier
from apps.suppliers.forms import SupplierForm


# ============================================
# SUPPLIER VIEWS
# ============================================

@login_required
def supplier_list(request):
    suppliers = Supplier.objects.all()
    context = {'title': 'Fournisseurs', 'suppliers': suppliers}
    return render(request, 'purchases/supplier_list.html', context)


@login_required
def supplier_create(request):
    if request.method == 'POST':
        form = SupplierForm(request.POST)
        if form.is_valid():
            supplier = form.save(commit=False)
            supplier.created_by = request.user
            supplier.save()
            messages.success(request, _('Fournisseur créé avec succès !'))
            return redirect('purchases:supplier_list')
    else:
        form = SupplierForm()
    return render(request, 'purchases/supplier_form.html', {'title': 'Nouveau Fournisseur', 'form': form, 'is_edit': False})


@login_required
def supplier_edit(request, pk):
    supplier = get_object_or_404(Supplier, pk=pk)
    if request.method == 'POST':
        form = SupplierForm(request.POST, instance=supplier)
        if form.is_valid():
            form.save()
            messages.success(request, _('Fournisseur modifié avec succès !'))
            return redirect('purchases:supplier_list')
    else:
        form = SupplierForm(instance=supplier)
    return render(request, 'purchases/supplier_form.html', {'title': 'Modifier Fournisseur', 'form': form, 'is_edit': True})


# ============================================
# PURCHASE ORDER VIEWS
# ============================================

@login_required
def purchase_list(request):
    orders = PurchaseOrder.objects.select_related('supplier').all()
    context = {'title': 'Bons de commande', 'orders': orders}
    return render(request, 'purchases/purchase_list.html', context)


@login_required
def purchase_create(request):
    if request.method == 'POST':
        form = PurchaseOrderForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.created_by = request.user
            order.save()
            messages.success(request, _(f'Commande {order.order_number} créée ! Ajoutez des produits.'))
            return redirect('purchases:purchase_detail', pk=order.pk)
    else:
        form = PurchaseOrderForm()
    return render(request, 'purchases/purchase_form.html', {'title': 'Nouvelle Commande', 'form': form, 'is_edit': False})


@login_required
def purchase_detail(request, pk):
    order = get_object_or_404(PurchaseOrder.objects.prefetch_related('items__product'), pk=pk)
    items = order.items.all()
    payments = order.payments.all()
    
    context = {
        'title': f'Commande {order.order_number}',
        'order': order,
        'items': items,
        'payments': payments,
    }
    return render(request, 'purchases/purchase_detail.html', context)


@login_required
def purchase_add_item(request, pk):
    order = get_object_or_404(PurchaseOrder, pk=pk)
    
    if request.method == 'POST':
        form = PurchaseItemForm(request.POST)
        if form.is_valid():
            item = form.save(commit=False)
            item.purchase_order = order
            item.created_by = request.user
            item.save()
            messages.success(request, _(f'{item.product.name} ajouté à la commande.'))
            return redirect('purchases:purchase_detail', pk=order.pk)
    else:
        form = PurchaseItemForm()
    
    return render(request, 'purchases/purchase_add_item.html', {
        'title': 'Ajouter un produit',
        'form': form,
        'order': order,
    })


@login_required
def purchase_receive(request, pk):
    """Receive items and update stock."""
    order = get_object_or_404(PurchaseOrder, pk=pk)
    items = order.items.select_related('product').all()
    
    if request.method == 'POST':
        from apps.inventory.models import StockMovement
        
        for item in items:
            received_qty = int(request.POST.get(f'received_{item.id}', 0))
            if received_qty > 0:
                remaining = item.quantity - item.received_quantity
                qty = min(received_qty, remaining)
                
                # Update item
                item.received_quantity += qty
                item.save(update_fields=['received_quantity'])
                
                # Create stock movement (IN)
                StockMovement.objects.create(
                    product=item.product,
                    warehouse=order.warehouse,
                    movement_type='IN',
                    quantity=qty,
                    unit_price=item.unit_price,
                    reference=order.order_number,
                    description=f'Réception commande {order.order_number}',
                    created_by=request.user
                )
        
        order.update_status()
        messages.success(request, 'Réception enregistrée et stock mis à jour !')
        return redirect('purchases:purchase_detail', pk=order.pk)
    
    # Calculer le reste pour chaque item
    for item in items:
        item.remaining = item.quantity - item.received_quantity
    
    return render(request, 'purchases/purchase_receive.html', {
        'title': f'Réception - {order.order_number}',
        'order': order,
        'items': items,
    })


@login_required
def purchase_payment(request, pk):
    """Add payment to purchase order."""
    order = get_object_or_404(PurchaseOrder, pk=pk)
    
    if request.method == 'POST':
        form = PurchasePaymentForm(request.POST)
        if form.is_valid():
            payment = form.save(commit=False)
            payment.purchase_order = order
            payment.created_by = request.user
            payment.save()
            messages.success(request, _(f'Paiement de {payment.amount} FCFA enregistré.'))
            return redirect('purchases:purchase_detail', pk=order.pk)
    else:
        form = PurchasePaymentForm(initial={
            'amount': order.remaining_amount,
            'payment_date': None,
        })
    
    return render(request, 'purchases/purchase_payment.html', {
        'title': f'Paiement - {order.order_number}',
        'form': form,
        'order': order,
    })