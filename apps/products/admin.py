from django.contrib import admin
from .models import Category, Brand, Unit, Product, ProductImage

class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'parent', 'is_active', 'created_at']
    list_filter = ['is_active']
    search_fields = ['name']
    prepopulated_fields = {'slug': ('name',)}

@admin.register(Brand)
class BrandAdmin(admin.ModelAdmin):
    list_display = ['name', 'website', 'is_active']
    list_filter = ['is_active']
    search_fields = ['name']
    prepopulated_fields = {'slug': ('name',)}

@admin.register(Unit)
class UnitAdmin(admin.ModelAdmin):
    list_display = ['name', 'symbol', 'type', 'is_active']
    list_filter = ['type', 'is_active']
    search_fields = ['name', 'symbol']

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'sku', 'category', 'brand', 'cost_price', 'selling_price', 'current_stock', 'status']
    list_filter = ['status', 'category', 'brand', 'tax_rate']
    search_fields = ['name', 'sku', 'barcode', 'description']
    list_editable = ['cost_price', 'selling_price', 'status']
    prepopulated_fields = {'slug': ('name',)}
    inlines = [ProductImageInline]
    fieldsets = (
        ('Identifiants', {'fields': ('sku', 'barcode', 'name', 'slug')}),
        ('Classification', {'fields': ('category', 'brand', 'unit')}),
        ('Prix', {'fields': ('cost_price', 'selling_price', 'wholesale_price', 'tax_rate', 'max_discount')}),
        ('Stock', {'fields': ('current_stock', 'min_stock', 'max_stock', 'alert_stock')}),
        ('Dimensions', {'fields': ('weight', 'length', 'width', 'height')}),
        ('Image & Statut', {'fields': ('image', 'status', 'is_featured')}),
        ('Description', {'fields': ('short_description', 'description', 'internal_notes', 'seo_keywords')}),
    )

@admin.register(ProductImage)
class ProductImageAdmin(admin.ModelAdmin):
    list_display = ['product', 'caption', 'is_primary', 'order']
    list_filter = ['is_primary']