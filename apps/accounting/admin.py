from django.contrib import admin
from .models import Account, Journal, AccountingEntry, AccountingLine, CashRegister, CashMovement, BankAccount, BankTransaction

class AccountingLineInline(admin.TabularInline):
    model = AccountingLine
    extra = 2
    fields = ['account', 'is_debit', 'amount', 'description']

@admin.register(Account)
class AccountAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'account_type', 'is_active']
    list_filter = ['account_type', 'is_active']
    search_fields = ['code', 'name']

@admin.register(Journal)
class JournalAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'is_active']

@admin.register(AccountingEntry)
class AccountingEntryAdmin(admin.ModelAdmin):
    list_display = ['journal', 'entry_date', 'reference', 'description', 'is_posted']
    list_filter = ['is_posted', 'journal']
    search_fields = ['reference', 'description']
    inlines = [AccountingLineInline]
    date_hierarchy = 'entry_date'

@admin.register(AccountingLine)
class AccountingLineAdmin(admin.ModelAdmin):
    list_display = ['entry', 'account', 'is_debit', 'amount']

@admin.register(CashRegister)
class CashRegisterAdmin(admin.ModelAdmin):
    list_display = ['name', 'balance', 'is_active']

@admin.register(CashMovement)
class CashMovementAdmin(admin.ModelAdmin):
    list_display = ['cash_register', 'movement_type', 'amount', 'description', 'movement_date']
    list_filter = ['movement_type']
    date_hierarchy = 'movement_date'

@admin.register(BankAccount)
class BankAccountAdmin(admin.ModelAdmin):
    list_display = ['bank_name', 'account_number', 'account_name', 'balance', 'is_active']

@admin.register(BankTransaction)
class BankTransactionAdmin(admin.ModelAdmin):
    list_display = ['bank_account', 'transaction_type', 'amount', 'description', 'transaction_date']
    list_filter = ['transaction_type']
    date_hierarchy = 'transaction_date'