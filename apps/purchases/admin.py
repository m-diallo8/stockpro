from django.contrib import admin
from .models import PurchaseOrder, PurchaseItem, PurchaseReceipt, PurchasePayment

class PurchaseItemInline(admin.TabularInline):
    model = PurchaseItem
    extra = 1
    fields = ['product', 'quantity', 'received_quantity', 'unit_price']

class PurchasePaymentInline(admin.TabularInline):
    model = PurchasePayment
    extra = 0
    fields = ['amount', 'payment_date', 'payment_method', 'reference']

@admin.register(PurchaseOrder)
class PurchaseOrderAdmin(admin.ModelAdmin):
    list_display = ['order_number', 'supplier', 'status', 'total_amount', 'paid_amount', 'order_date']
    list_filter = ['status', 'order_date']
    search_fields = ['order_number', 'supplier__company_name', 'notes']
    inlines = [PurchaseItemInline, PurchasePaymentInline]
    date_hierarchy = 'order_date'

@admin.register(PurchaseItem)
class PurchaseItemAdmin(admin.ModelAdmin):
    list_display = ['purchase_order', 'product', 'quantity', 'received_quantity', 'unit_price', 'total_price']
    search_fields = ['product__name', 'purchase_order__order_number']

@admin.register(PurchaseReceipt)
class PurchaseReceiptAdmin(admin.ModelAdmin):
    list_display = ['receipt_number', 'purchase_order', 'warehouse', 'receipt_date']

@admin.register(PurchasePayment)
class PurchasePaymentAdmin(admin.ModelAdmin):
    list_display = ['purchase_order', 'amount', 'payment_date', 'payment_method', 'reference']
    list_filter = ['payment_method', 'payment_date']
    date_hierarchy = 'payment_date'