"""
Views for simplified accounting.
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum, Q
from django.utils.translation import gettext_lazy as _
from django.utils import timezone

from .models import (
    Account, Journal, AccountingEntry, AccountingLine,
    CashRegister, CashMovement, BankAccount, BankTransaction
)
from apps.invoices.models import Invoice


# ============================================
# DASHBOARD COMPTABLE
# ============================================

@login_required
def accounting_dashboard(request):
    """Main accounting dashboard."""
    # Totals
    total_income = Account.objects.filter(account_type='INCOME').first()
    total_expense = Account.objects.filter(account_type='EXPENSE').first()
    
    # Cash
    cash_registers = CashRegister.objects.filter(is_active=True)
    total_cash = sum(cr.balance for cr in cash_registers)
    
    # Bank
    bank_accounts = BankAccount.objects.filter(is_active=True)
    total_bank = sum(ba.balance for ba in bank_accounts)
    
    # Receivables (créances)
    unpaid_invoices = Invoice.objects.filter(status__in=['ISSUED', 'PARTIALLY_PAID'])
    total_receivables = sum(inv.remaining_amount for inv in unpaid_invoices)
    
    # Payables (dettes)
    from apps.purchases.models import PurchaseOrder
    unpaid_purchases = PurchaseOrder.objects.filter(status__in=['RECEIVED', 'PARTIALLY_PAID'])
    total_payables = sum(po.remaining_amount for po in unpaid_purchases)
    
    context = {
        'title': 'Comptabilité',
        'total_cash': total_cash,
        'total_bank': total_bank,
        'total_receivables': total_receivables,
        'total_payables': total_payables,
        'cash_registers': cash_registers,
        'bank_accounts': bank_accounts,
        'unpaid_invoices': unpaid_invoices[:10],
        'unpaid_purchases': unpaid_purchases[:10],
    }
    return render(request, 'accounting/dashboard.html', context)


# ============================================
# JOURNAL
# ============================================

@login_required
def journal_list(request):
    """Display journal entries."""
    entries = AccountingEntry.objects.select_related('journal').prefetch_related('lines__account')[:100]
    
    context = {
        'title': 'Journal',
        'entries': entries,
    }
    return render(request, 'accounting/journal_list.html', context)


@login_required
def journal_create(request):
    """Create a new journal entry."""
    if request.method == 'POST':
        journal_id = request.POST.get('journal')
        entry_date = request.POST.get('entry_date')
        description = request.POST.get('description')
        reference = request.POST.get('reference', '')
        
        journal = get_object_or_404(Journal, pk=journal_id)
        
        entry = AccountingEntry.objects.create(
            journal=journal,
            entry_date=entry_date,
            description=description,
            reference=reference,
            created_by=request.user
        )
        
        messages.success(request, _('Écriture créée. Ajoutez les lignes.'))
        return redirect('accounting:journal_detail', pk=entry.pk)
    
    journals = Journal.objects.filter(is_active=True)
    context = {
        'title': 'Nouvelle Écriture',
        'journals': journals,
    }
    return render(request, 'accounting/journal_form.html', context)


@login_required
def journal_detail(request, pk):
    """Display journal entry details."""
    entry = get_object_or_404(AccountingEntry.objects.prefetch_related('lines__account'), pk=pk)
    
    if request.method == 'POST':
        # Add line to entry
        account_id = request.POST.get('account')
        is_debit = request.POST.get('is_debit') == 'on'
        amount = request.POST.get('amount')
        line_desc = request.POST.get('line_description', '')
        
        account = get_object_or_404(Account, pk=account_id)
        
        AccountingLine.objects.create(
            entry=entry,
            account=account,
            is_debit=is_debit,
            amount=amount,
            description=line_desc,
            created_by=request.user
        )
        messages.success(request, _('Ligne ajoutée.'))
        return redirect('accounting:journal_detail', pk=entry.pk)
    
    accounts = Account.objects.filter(is_active=True)
    
    context = {
        'title': f'Écriture - {entry.reference or entry.pk}',
        'entry': entry,
        'accounts': accounts,
    }
    return render(request, 'accounting/journal_detail.html', context)


# ============================================
# GRAND LIVRE
# ============================================

@login_required
def general_ledger(request):
    """Display general ledger."""
    account_id = request.GET.get('account', '')
    
    accounts = Account.objects.filter(is_active=True)
    selected_account = None
    lines = None
    
    if account_id:
        selected_account = get_object_or_404(Account, pk=account_id)
        # Get all lines for this account - utilise le related_name 'lines'
        account_lines = selected_account.lines.select_related('entry__journal').order_by('entry__entry_date')
        
        lines = []
        for line in account_lines:
            if line.is_debit:
                lines.append({
                    'date': line.entry.entry_date,
                    'description': line.entry.description,
                    'debit': line.amount,
                    'credit': 0
                })
            else:
                lines.append({
                    'date': line.entry.entry_date,
                    'description': line.entry.description,
                    'debit': 0,
                    'credit': line.amount
                })
    
    context = {
        'title': 'Grand Livre',
        'accounts': accounts,
        'selected_account': selected_account,
        'lines': lines,
    }
    return render(request, 'accounting/general_ledger.html', context)


# ============================================
# BALANCE
# ============================================

@login_required
def trial_balance(request):
    """Display trial balance."""
    accounts = Account.objects.filter(is_active=True)
    
    balance_data = []
    total_debit = 0
    total_credit = 0
    
    for account in accounts:
        balance = account.balance
        if balance != 0:
            if balance > 0:
                debit = balance
                credit = 0
                total_debit += balance
            else:
                debit = 0
                credit = abs(balance)
                total_credit += abs(balance)
            
            balance_data.append({
                'account': account,
                'debit': debit,
                'credit': credit,
            })
    
    context = {
        'title': 'Balance',
        'balance_data': balance_data,
        'total_debit': total_debit,
        'total_credit': total_credit,
    }
    return render(request, 'accounting/trial_balance.html', context)


# ============================================
# CAISSE
# ============================================

@login_required
def cash_register(request):
    """Display cash register."""
    cash_reg = CashRegister.objects.first()
    if not cash_reg:
        cash_reg = CashRegister.objects.create(name="Caisse principale")
    
    movements = cash_reg.movements.all()[:50]
    
    if request.method == 'POST':
        movement_type = request.POST.get('movement_type')
        amount = request.POST.get('amount')
        description = request.POST.get('description')
        
        CashMovement.objects.create(
            cash_register=cash_reg,
            movement_type=movement_type,
            amount=amount,
            description=description,
            created_by=request.user
        )
        messages.success(request, _('Mouvement enregistré.'))
        return redirect('accounting:cash_register')
    
    context = {
        'title': 'Caisse',
        'cash_register': cash_reg,
        'movements': movements,
    }
    return render(request, 'accounting/cash_register.html', context)


# ============================================
# BANQUE
# ============================================

@login_required
def bank_list(request):
    """Display bank accounts."""
    bank_accounts = BankAccount.objects.filter(is_active=True)
    
    context = {
        'title': 'Comptes Bancaires',
        'bank_accounts': bank_accounts,
    }
    return render(request, 'accounting/bank_list.html', context)


# ============================================
# INCOME STATEMENT (COMPTE DE RÉSULTAT)
# ============================================

@login_required
def income_statement(request):
    """Display simplified income statement."""
    # Income accounts
    income_accounts = Account.objects.filter(account_type='INCOME', is_active=True)
    total_income = sum(acc.balance for acc in income_accounts)
    
    # Expense accounts
    expense_accounts = Account.objects.filter(account_type='EXPENSE', is_active=True)
    total_expense = sum(acc.balance for acc in expense_accounts)
    
    # Calculate from actual sales and purchases
    from apps.sales.models import Sale
    from apps.purchases.models import PurchaseOrder
    
    total_sales = Sale.objects.filter(status__in=['PAID', 'COMPLETED']).aggregate(
        total=Sum('total_amount'))['total'] or 0
    total_purchases = PurchaseOrder.objects.filter(status__in=['RECEIVED', 'PAID', 'COMPLETED']).aggregate(
        total=Sum('total_amount'))['total'] or 0
    
    net_income = total_sales - total_purchases
    
    context = {
        'title': 'Compte de Résultat',
        'total_income': total_sales,
        'total_expense': total_purchases,
        'net_income': net_income,
    }
    return render(request, 'accounting/income_statement.html', context)


# ============================================
# BALANCE SHEET (BILAN)
# ============================================

@login_required
def balance_sheet(request):
    """Display simplified balance sheet."""
    # Assets
    cash_total = sum(cr.balance for cr in CashRegister.objects.filter(is_active=True))
    bank_total = sum(ba.balance for ba in BankAccount.objects.filter(is_active=True))
    
    from apps.inventory.models import StockItem
    stock_value = sum(item.stock_value for item in StockItem.objects.filter(quantity__gt=0))
    
    unpaid_invoices = Invoice.objects.filter(status__in=['ISSUED', 'PARTIALLY_PAID'])
    receivables = sum(inv.remaining_amount for inv in unpaid_invoices)
    
    total_assets = cash_total + bank_total + stock_value + receivables
    
    # Liabilities
    from apps.purchases.models import PurchaseOrder
    unpaid_purchases = PurchaseOrder.objects.filter(status__in=['RECEIVED', 'PARTIALLY_PAID'])
    payables = sum(po.remaining_amount for po in unpaid_purchases)
    
    # Equity = Assets - Liabilities
    equity = total_assets - payables
    
    context = {
        'title': 'Bilan',
        'cash_total': cash_total,
        'bank_total': bank_total,
        'stock_value': stock_value,
        'receivables': receivables,
        'total_assets': total_assets,
        'payables': payables,
        'total_liabilities': payables,
        'equity': equity,
        'total_liabilities_equity': payables + equity,
    }
    return render(request, 'accounting/balance_sheet.html', context)