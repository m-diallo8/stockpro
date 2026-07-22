from django.contrib import admin
from .models import MobilePaymentConfig, MobilePaymentTransaction

@admin.register(MobilePaymentConfig)
class MobilePaymentConfigAdmin(admin.ModelAdmin):
    list_display = ['provider', 'is_active', 'merchant_id']

@admin.register(MobilePaymentTransaction)
class MobilePaymentTransactionAdmin(admin.ModelAdmin):
    list_display = ['transaction_id', 'provider', 'phone_number', 'amount', 'status', 'created_at']
    list_filter = ['provider', 'status']
    search_fields = ['transaction_id', 'phone_number', 'reference']