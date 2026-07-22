from django.contrib import admin
from .models import Sale, SaleItem, SalePayment

class SaleItemInline(admin.TabularInline):
    model = SaleItem
    extra = 0
    fields = ['product', 'quantity', 'unit_price', 'discount', 'total_price']
    readonly_fields = ['total_price']

class SalePaymentInline(admin.TabularInline):
    model = SalePayment
    extra = 0
    fields = ['amount', 'payment_date', 'payment_method', 'reference']

@admin.register(Sale)
class SaleAdmin(admin.ModelAdmin):
    list_display = ['sale_number', 'customer', 'sale_type', 'status', 'total_amount', 'paid_amount', 'sale_date']
    list_filter = ['status', 'sale_type', 'sale_date']
    search_fields = ['sale_number', 'customer__first_name', 'customer__company_name']
    inlines = [SaleItemInline, SalePaymentInline]
    date_hierarchy = 'sale_date'

@admin.register(SaleItem)
class SaleItemAdmin(admin.ModelAdmin):
    list_display = ['sale', 'product', 'quantity', 'unit_price', 'total_price']

@admin.register(SalePayment)
class SalePaymentAdmin(admin.ModelAdmin):
    list_display = ['sale', 'amount', 'payment_method', 'payment_date']
    list_filter = ['payment_method']