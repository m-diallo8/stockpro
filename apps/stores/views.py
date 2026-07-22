from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Store, StoreTransfer

@login_required
def store_list(request):
    stores = Store.objects.all()
    return render(request, 'stores/store_list.html', {'title': 'Boutiques', 'stores': stores})

@login_required
def store_create(request):
    if request.method == 'POST':
        store = Store(
            name=request.POST.get('name'),
            code=request.POST.get('code'),
            address=request.POST.get('address', ''),
            city=request.POST.get('city', ''),
            phone=request.POST.get('phone', ''),
            email=request.POST.get('email', ''),
            created_by=request.user
        )
        store.save()
        messages.success(request, 'Boutique créée avec succès !')
        return redirect('stores:list')
    return render(request, 'stores/store_form.html', {'title': 'Nouvelle Boutique'})

@login_required
def store_detail(request, pk):
    store = get_object_or_404(Store, pk=pk)
    transfers = store.transfers_out.all()[:10]
    return render(request, 'stores/store_detail.html', {'title': store.name, 'store': store, 'transfers': transfers})

@login_required
def transfer_create(request):
    if request.method == 'POST':
        transfer = StoreTransfer(
            from_store_id=request.POST.get('from_store'),
            to_store_id=request.POST.get('to_store'),
            product_id=request.POST.get('product'),
            quantity=request.POST.get('quantity'),
            notes=request.POST.get('notes', ''),
            created_by=request.user
        )
        transfer.save()
        messages.success(request, 'Transfert créé avec succès !')
        return redirect('stores:transfer_list')
    stores = Store.objects.filter(is_active=True)
    return render(request, 'stores/transfer_form.html', {'title': 'Nouveau Transfert', 'stores': stores})

@login_required
def transfer_list(request):
    transfers = StoreTransfer.objects.all()[:50]
    return render(request, 'stores/transfer_list.html', {'title': 'Transferts', 'transfers': transfers})