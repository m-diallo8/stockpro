from django.contrib import admin
from .models import Store, StoreTransfer

@admin.register(Store)
class StoreAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'city', 'is_active', 'created_at']
    list_filter = ['is_active', 'city']
    search_fields = ['name', 'code', 'city']

@admin.register(StoreTransfer)
class StoreTransferAdmin(admin.ModelAdmin):
    list_display = ['from_store', 'to_store', 'product', 'quantity', 'status', 'created_at']
    list_filter = ['status']