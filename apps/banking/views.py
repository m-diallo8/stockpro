from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse
from .services import BankImportService
from apps.accounting.models import BankAccount

@login_required
def bank_dashboard(request):
    accounts = BankAccount.objects.filter(is_active=True)
    return render(request, 'banking/dashboard.html', {'title': 'Banque', 'accounts': accounts})

@login_required
def import_statement(request):
    if request.method == 'POST' and request.FILES.get('file'):
        account_id = request.POST.get('account')
        try:
            count = BankImportService.import_csv(account_id, request.FILES['file'])
            messages.success(request, f'{count} transactions importées !')
        except Exception as e:
            messages.error(request, f'Erreur: {e}')
        return redirect('banking:dashboard')
    accounts = BankAccount.objects.filter(is_active=True)
    return render(request, 'banking/import.html', {'title': 'Importer relevé', 'accounts': accounts})

@login_required
def export_statement(request, account_id):
    csv_data = BankImportService.export_csv(account_id)
    response = HttpResponse(csv_data, content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="releve.csv"'
    return response