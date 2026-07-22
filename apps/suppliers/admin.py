from django.contrib import admin
from .models import Supplier

@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    list_display = ['company_name', 'contact_name', 'email', 'phone', 'city', 'current_balance', 'is_active']
    list_filter = ['is_active', 'city', 'country']
    search_fields = ['company_name', 'contact_name', 'email', 'phone', 'tax_id']