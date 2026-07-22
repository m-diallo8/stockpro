from django.contrib import admin
from .models import Budget, BudgetLine

class BudgetLineInline(admin.TabularInline):
    model = BudgetLine
    extra = 1

@admin.register(Budget)
class BudgetAdmin(admin.ModelAdmin):
    list_display = ['name', 'amount', 'spent', 'remaining', 'fiscal_year', 'is_active']
    list_filter = ['is_active', 'fiscal_year']
    inlines = [BudgetLineInline]