"""Module Import/Export Bancaire"""
import csv
import io
from decimal import Decimal
from datetime import datetime
from django.utils import timezone
from apps.accounting.models import BankAccount, BankTransaction, AccountingEntry, AccountingLine

class BankImportService:
    """Service d'import de relevés bancaires"""
    
    @staticmethod
    def import_csv(bank_account_id, file):
        """Importer un relevé CSV"""
        file_data = file.read().decode('utf-8-sig')
        reader = csv.DictReader(io.StringIO(file_data), delimiter=';')
        
        bank_account = BankAccount.objects.get(pk=bank_account_id)
        imported = 0
        
        for row in reader:
            transaction = BankTransaction.objects.create(
                bank_account=bank_account,
                transaction_type='DEPOSIT' if float(row.get('amount', 0)) > 0 else 'WITHDRAWAL',
                amount=abs(Decimal(row.get('amount', 0))),
                description=row.get('description', ''),
                reference=row.get('reference', ''),
                transaction_date=datetime.strptime(row.get('date', ''), '%d/%m/%Y').date()
            )
            imported += 1
        
        return imported
    
    @staticmethod
    def export_csv(bank_account_id):
        """Exporter les transactions en CSV"""
        transactions = BankTransaction.objects.filter(bank_account_id=bank_account_id)
        output = io.StringIO()
        writer = csv.writer(output, delimiter=';')
        writer.writerow(['date', 'description', 'amount', 'reference', 'type'])
        
        for t in transactions:
            writer.writerow([
                t.transaction_date.strftime('%d/%m/%Y'),
                t.description,
                str(t.amount if t.transaction_type == 'DEPOSIT' else -t.amount),
                t.reference or '',
                t.get_transaction_type_display()
            ])
        
        return output.getvalue()
    
    @staticmethod
    def auto_reconcile(bank_account_id):
        """Rapprochement bancaire automatique"""
        bank_account = BankAccount.objects.get(pk=bank_account_id)
        transactions = bank_account.transactions.filter(reference__isnull=False)
        
        reconciled = 0
        for t in transactions:
            # Chercher une écriture comptable correspondante
            entry = AccountingEntry.objects.filter(reference=t.reference).first()
            if entry:
                t.reconciled = True
                t.save()
                reconciled += 1
        
        return reconciled