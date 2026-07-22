from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import BaseModel

class Budget(BaseModel):
    name = models.CharField(_('Nom'), max_length=200)
    description = models.TextField(_('Description'), blank=True)
    amount = models.DecimalField(_('Montant total'), max_digits=15, decimal_places=2)
    spent = models.DecimalField(_('Dépensé'), max_digits=15, decimal_places=2, default=0)
    remaining = models.DecimalField(_('Restant'), max_digits=15, decimal_places=2, default=0)
    category = models.CharField(_('Catégorie'), max_length=100, blank=True)
    department = models.CharField(_('Département'), max_length=100, blank=True)
    fiscal_year = models.IntegerField(_('Année fiscale'), default=2024)
    start_date = models.DateField(_('Date début'))
    end_date = models.DateField(_('Date fin'))
    is_active = models.BooleanField(_('Actif'), default=True)
    class Meta:
        verbose_name = _('Budget')
        verbose_name_plural = _('Budgets')
    def __str__(self): return f'{self.name} - {self.fiscal_year}'
    def save(self, *args, **kwargs):
        self.remaining = self.amount - self.spent
        super().save(*args, **kwargs)
    @property
    def progress_percentage(self):
        if self.amount > 0: return min(100, int((self.spent / self.amount) * 100))
        return 0

class BudgetLine(BaseModel):
    budget = models.ForeignKey(Budget, on_delete=models.CASCADE, related_name='lines')
    description = models.CharField(_('Description'), max_length=300)
    planned_amount = models.DecimalField(_('Montant prévu'), max_digits=15, decimal_places=2)
    actual_amount = models.DecimalField(_('Montant réel'), max_digits=15, decimal_places=2, default=0)
    date = models.DateField(_('Date'), blank=True, null=True)
    class Meta:
        verbose_name = _('Ligne budgétaire')
        verbose_name_plural = _('Lignes budgétaires')
