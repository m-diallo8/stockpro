"""
Views for mobile payment processing.
"""
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from .models import OrangeMoneyService, WaveService, MobilePaymentTransaction


@login_required
def process_mobile_payment(request):
    """Traiter un paiement mobile."""
    if request.method == 'POST':
        provider = request.POST.get('provider')
        phone = request.POST.get('phone')
        amount = request.POST.get('amount')
        reference = request.POST.get('reference', '')
        sale_id = request.POST.get('sale_id')
        
        try:
            if provider == 'ORANGE_MONEY':
                result = OrangeMoneyService.request_payment(phone, amount, reference)
            elif provider == 'WAVE':
                result = WaveService.request_payment(phone, amount, reference)
            else:
                return JsonResponse({'success': False, 'error': 'Fournisseur non supporté'})
            
            if result['success'] and sale_id:
                # Lier à la vente
                transaction = result['transaction']
                from apps.sales.models import Sale, SalePayment
                sale = Sale.objects.get(pk=sale_id)
                transaction.sale = sale
                transaction.save()
                
                # Créer le paiement
                SalePayment.objects.create(
                    sale=sale,
                    amount=amount,
                    payment_method='MOBILE',
                    reference=transaction.transaction_id,
                    created_by=request.user
                )
            
            return JsonResponse({
                'success': result['success'],
                'transaction_id': result['transaction'].transaction_id if result['success'] else None,
                'error': result.get('error')
            })
            
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})
    
    return JsonResponse({'success': False, 'error': 'Méthode non autorisée'})


@login_required
def payment_status(request, transaction_id):
    """Vérifier le statut d'un paiement."""
    transaction = MobilePaymentTransaction.objects.filter(
        transaction_id=transaction_id
    ).first()
    
    if transaction:
        return JsonResponse({
            'status': transaction.status,
            'amount': str(transaction.amount),
            'provider': transaction.get_provider_display(),
        })
    
    return JsonResponse({'status': 'NOT_FOUND'})