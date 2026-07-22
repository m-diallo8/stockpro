from django.contrib import admin
from .models import Asset, AssetDepreciation

@admin.register(Asset)
class AssetAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'category', 'purchase_date', 'purchase_price', 'net_book_value', 'status']
    list_filter = ['status', 'category']
    search_fields = ['name', 'code']

@admin.register(AssetDepreciation)
class AssetDepreciationAdmin(admin.ModelAdmin):
    list_display = ['asset', 'fiscal_year', 'period', 'amount', 'accumulated']