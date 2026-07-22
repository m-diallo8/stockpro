from django.contrib import admin
from .models import Warehouse, StockItem, StockMovement

@admin.register(Warehouse)
class WarehouseAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'city', 'is_active', 'is_default', 'manager_name']
    list_filter = ['is_active', 'is_default', 'city']
    search_fields = ['name', 'code', 'city']

@admin.register(StockItem)
class StockItemAdmin(admin.ModelAdmin):
    list_display = ['product', 'warehouse', 'quantity', 'min_quantity', 'max_quantity', 'location']
    list_filter = ['warehouse']
    search_fields = ['product__name', 'product__sku', 'location']
    list_editable = ['quantity', 'min_quantity', 'max_quantity']

@admin.register(StockMovement)
class StockMovementAdmin(admin.ModelAdmin):
    list_display = ['product', 'warehouse', 'movement_type', 'quantity', 'reference', 'created_at']
    list_filter = ['movement_type', 'warehouse', 'created_at']
    search_fields = ['product__name', 'reference', 'description']
    date_hierarchy = 'created_at'