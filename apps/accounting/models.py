"""
Models for simplified accounting.
"""
from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import BaseModel


class Account(BaseModel):
    """
    Chart of accounts / Plan comptable.
    """
    class AccountType(models.TextChoices):
        ASSET = 'ASSET', _('Actif')
        LIABILITY = 'LIABILITY', _('Passif')
        EQUITY = 'EQUITY', _('Capitaux propres')
        INCOME = 'INCOME', _('Produits')
        EXPENSE = 'EXPENSE', _('Charges')
    
    code = models.CharField(_("Code compte"), max_length=20, unique=True)
    name = models.CharField(_("Nom du compte"), max_length=200)
    account_type = models.CharField(_("Type"), max_length=20, choices=AccountType.choices)
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='children')
    description = models.TextField(_("Description"), blank=True, null=True)
    is_active = models.BooleanField(_("Actif"), default=True)
    
    class Meta:
        verbose_name = _("Compte comptable")
        verbose_name_plural = _("Plan comptable")
        ordering = ['code']
    
    def __str__(self):
        return f"{self.code} - {self.name}"
    
    @property
    def balance(self):
        """Calculate account balance."""
        debits = self.lines.filter(is_debit=True).aggregate(total=models.Sum('amount'))['total'] or 0
        credits = self.lines.filter(is_debit=False).aggregate(total=models.Sum('amount'))['total'] or 0
        
        if self.account_type in ['ASSET', 'EXPENSE']:
            return debits - credits
        return credits - debits


class Journal(BaseModel):
    """
    Accounting journal / Journal comptable.
    """
    code = models.CharField(_("Code"), max_length=10, unique=True)
    name = models.CharField(_("Nom"), max_length=200)
    description = models.TextField(_("Description"), blank=True, null=True)
    is_active = models.BooleanField(_("Actif"), default=True)
    
    class Meta:
        verbose_name = _("Journal")
        verbose_name_plural = _("Journaux")
        ordering = ['code']
    
    def __str__(self):
        return f"{self.code} - {self.name}"


class AccountingEntry(BaseModel):
    """
    Accounting entry / Écriture comptable.
    """
    journal = models.ForeignKey(Journal, on_delete=models.PROTECT, related_name='entries', verbose_name=_("Journal"))
    entry_date = models.DateField(_("Date"))
    reference = models.CharField(_("Référence"), max_length=100, blank=True, null=True)
    description = models.TextField(_("Libellé"))
    is_posted = models.BooleanField(_("Validée"), default=False)
    
    class Meta:
        verbose_name = _("Écriture comptable")
        verbose_name_plural = _("Écritures comptables")
        ordering = ['-entry_date', '-created_at']
    
    def __str__(self):
        return f"{self.journal.code} - {self.entry_date} - {self.reference or ''}"
    
    @property
    def total_debit(self):
        return self.lines.filter(is_debit=True).aggregate(total=models.Sum('amount'))['total'] or 0
    
    @property
    def total_credit(self):
        return self.lines.filter(is_debit=False).aggregate(total=models.Sum('amount'))['total'] or 0
    
    @property
    def is_balanced(self):
        return self.total_debit == self.total_credit


class AccountingLine(BaseModel):
    """
    Line in an accounting entry / Ligne d'écriture.
    """
    entry = models.ForeignKey(AccountingEntry, on_delete=models.CASCADE, related_name='lines', verbose_name=_("Écriture"))
    account = models.ForeignKey(Account, on_delete=models.PROTECT, related_name='lines', verbose_name=_("Compte"))
    is_debit = models.BooleanField(_("Débit"), default=True)
    amount = models.DecimalField(_("Montant"), max_digits=15, decimal_places=2)
    description = models.CharField(_("Description"), max_length=300, blank=True, null=True)
    
    class Meta:
        verbose_name = _("Ligne d'écriture")
        verbose_name_plural = _("Lignes d'écriture")
    
    def __str__(self):
        sens = "Débit" if self.is_debit else "Crédit"
        return f"{self.account.code} - {sens} : {self.amount}"


class CashRegister(BaseModel):
    """
    Cash register / Caisse.
    """
    name = models.CharField(_("Nom"), max_length=100, default="Caisse principale")
    balance = models.DecimalField(_("Solde"), max_digits=15, decimal_places=2, default=0)
    is_active = models.BooleanField(_("Active"), default=True)
    
    class Meta:
        verbose_name = _("Caisse")
        verbose_name_plural = _("Caisses")
    
    def __str__(self):
        return self.name


class CashMovement(BaseModel):
    """
    Cash movement / Mouvement de caisse.
    """
    class MovementType(models.TextChoices):
        IN = 'IN', _('Entrée')
        OUT = 'OUT', _('Sortie')
    
    cash_register = models.ForeignKey(CashRegister, on_delete=models.CASCADE, related_name='movements')
    movement_type = models.CharField(_("Type"), max_length=10, choices=MovementType.choices)
    amount = models.DecimalField(_("Montant"), max_digits=15, decimal_places=2)
    description = models.TextField(_("Description"))
    reference = models.CharField(_("Référence"), max_length=100, blank=True, null=True)
    movement_date = models.DateTimeField(_("Date"), auto_now_add=True)
    
    class Meta:
        verbose_name = _("Mouvement de caisse")
        verbose_name_plural = _("Mouvements de caisse")
        ordering = ['-movement_date']
    
    def __str__(self):
        return f"{self.get_movement_type_display()} : {self.amount} FCFA"
    
    def save(self, *args, **kwargs):
        is_new = self.pk is None
        super().save(*args, **kwargs)
        if is_new:
            if self.movement_type == 'IN':
                self.cash_register.balance += self.amount
            else:
                self.cash_register.balance -= self.amount
            self.cash_register.save(update_fields=['balance'])


class BankAccount(BaseModel):
    """
    Bank account / Compte bancaire.
    """
    bank_name = models.CharField(_("Banque"), max_length=100)
    account_number = models.CharField(_("N° compte"), max_length=50)
    account_name = models.CharField(_("Intitulé"), max_length=200)
    balance = models.DecimalField(_("Solde"), max_digits=15, decimal_places=2, default=0)
    is_active = models.BooleanField(_("Actif"), default=True)
    
    class Meta:
        verbose_name = _("Compte bancaire")
        verbose_name_plural = _("Comptes bancaires")
    
    def __str__(self):
        return f"{self.bank_name} - {self.account_number}"


class BankTransaction(BaseModel):
    """
    Bank transaction / Transaction bancaire.
    """
    class TransactionType(models.TextChoices):
        DEPOSIT = 'DEPOSIT', _('Dépôt')
        WITHDRAWAL = 'WITHDRAWAL', _('Retrait')
        TRANSFER = 'TRANSFER', _('Virement')
    
    bank_account = models.ForeignKey(BankAccount, on_delete=models.CASCADE, related_name='transactions')
    transaction_type = models.CharField(_("Type"), max_length=20, choices=TransactionType.choices)
    amount = models.DecimalField(_("Montant"), max_digits=15, decimal_places=2)
    description = models.TextField(_("Description"))
    reference = models.CharField(_("Référence"), max_length=100, blank=True, null=True)
    transaction_date = models.DateField(_("Date"))
    
    class Meta:
        verbose_name = _("Transaction bancaire")
        verbose_name_plural = _("Transactions bancaires")
        ordering = ['-transaction_date']
    
    def __str__(self):
        return f"{self.get_transaction_type_display()} : {self.amount} FCFA"
    
    def save(self, *args, **kwargs):
        is_new = self.pk is None
        super().save(*args, **kwargs)
        if is_new:
            if self.transaction_type == 'DEPOSIT':
                self.bank_account.balance += self.amount
            else:
                self.bank_account.balance -= self.amount
            self.bank_account.save(update_fields=['balance'])