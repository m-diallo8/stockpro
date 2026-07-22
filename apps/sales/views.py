"""
Views for sales management.
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils.translation import gettext_lazy as _
from django.db.models import Sum

from .models import Sale, SaleItem, SalePayment
from .forms import CustomerForm, SaleForm, SaleItemForm, SalePaymentForm
from apps.customers.models import Customer


# ============================================
# CUSTOMER VIEWS
# ============================================

@login_required
def customer_list(request):
    customers = Customer.objects.all()
    context = {'title': 'Clients', 'customers': customers}
    return render(request, 'sales/customer_list.html', context)


@login_required
def customer_create(request):
    if request.method == 'POST':
        form = CustomerForm(request.POST)
        if form.is_valid():
            customer = form.save(commit=False)
            customer.created_by = request.user
            customer.save()
            messages.success(request, _('Client créé avec succès !'))
            return redirect('sales:customer_list')
    else:
        form = CustomerForm()
    return render(request, 'sales/customer_form.html', {'title': 'Nouveau Client', 'form': form, 'is_edit': False})


@login_required
def customer_edit(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    if request.method == 'POST':
        form = CustomerForm(request.POST, instance=customer)
        if form.is_valid():
            form.save()
            messages.success(request, _('Client modifié avec succès !'))
            return redirect('sales:customer_list')
    else:
        form = CustomerForm(instance=customer)
    return render(request, 'sales/customer_form.html', {'title': 'Modifier Client', 'form': form, 'is_edit': True})


# ============================================
# SALE VIEWS
# ============================================

@login_required
def sale_list(request):
    sales = Sale.objects.select_related('customer').all()[:50]
    context = {'title': 'Ventes', 'sales': sales}
    return render(request, 'sales/sale_list.html', context)


@login_required
def sale_create(request):
    """Create a new sale (point of sale)."""
    if request.method == 'POST':
        form = SaleForm(request.POST)
        if form.is_valid():
            sale = form.save(commit=False)
            sale.created_by = request.user
            sale.status = Sale.SaleStatus.DRAFT
            sale.save()
            messages.success(request, _('Vente créée ! Ajoutez des produits.'))
            return redirect('sales:sale_detail', pk=sale.pk)
    else:
        form = SaleForm()
    return render(request, 'sales/sale_form.html', {'title': 'Nouvelle Vente', 'form': form})


@login_required
def sale_detail(request, pk):
    sale = get_object_or_404(Sale.objects.prefetch_related('items__product', 'payments'), pk=pk)
    items = sale.items.all()
    payments = sale.payments.all()
    
    context = {
        'title': f'Vente {sale.sale_number}',
        'sale': sale,
        'items': items,
        'payments': payments,
    }
    return render(request, 'sales/sale_detail.html', context)


@login_required
def sale_add_item(request, pk):
    sale = get_object_or_404(Sale, pk=pk)
    
    if request.method == 'POST':
        form = SaleItemForm(request.POST)
        if form.is_valid():
            item = form.save(commit=False)
            item.sale = sale
            item.created_by = request.user
            item.save()
            messages.success(request, _(f'{item.product.name} ajouté à la vente.'))
            return redirect('sales:sale_detail', pk=sale.pk)
    else:
        form = SaleItemForm()
    
    return render(request, 'sales/sale_add_item.html', {
        'title': 'Ajouter un produit',
        'form': form,
        'sale': sale,
    })


@login_required
def sale_confirm(request, pk):
    """Confirm sale and update stock."""
    sale = get_object_or_404(Sale, pk=pk)
    
    if request.method == 'POST':
        sale.status = Sale.SaleStatus.CONFIRMED
        sale.save()
        sale.update_stock()
        messages.success(request, _('Vente confirmée et stock mis à jour !'))
        return redirect('sales:sale_detail', pk=sale.pk)
    
    return render(request, 'sales/sale_confirm.html', {'sale': sale})


@login_required
def sale_payment(request, pk):
    """Add payment to sale."""
    sale = get_object_or_404(Sale, pk=pk)
    
    if request.method == 'POST':
        form = SalePaymentForm(request.POST)
        if form.is_valid():
            payment = form.save(commit=False)
            payment.sale = sale
            payment.created_by = request.user
            payment.save()
            messages.success(request, _(f'Paiement de {payment.amount} FCFA enregistré.'))
            return redirect('sales:sale_detail', pk=sale.pk)
    else:
        form = SalePaymentForm(initial={'amount': sale.remaining_amount})
    
    return render(request, 'sales/sale_payment.html', {
        'title': f'Paiement - {sale.sale_number}',
        'form': form,
        'sale': sale,
    })


@login_required
def sale_pos(request):
    """Point of sale (POS) interface."""
    from apps.products.models import Product
    products = Product.objects.filter(status='ACTIVE').select_related('category')[:50]
    
    context = {
        'title': 'Point de Vente',
        'products': products,
    }
    return render(request, 'sales/pos.html', context)