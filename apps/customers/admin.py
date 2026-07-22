from django.contrib import admin
from .models import Customer

@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ['full_name', 'customer_type', 'email', 'phone', 'city', 'credit_limit', 'current_balance', 'is_active']
    list_filter = ['customer_type', 'is_active', 'city']
    search_fields = ['first_name', 'last_name', 'company_name', 'email', 'phone']