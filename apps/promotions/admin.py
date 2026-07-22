from django.contrib import admin
from .models import Promotion, Coupon

@admin.register(Promotion)
class PromotionAdmin(admin.ModelAdmin):
    list_display = ['name', 'discount_type', 'discount_value', 'start_date', 'end_date', 'is_active', 'promo_code']
    list_filter = ['is_active', 'discount_type']
    search_fields = ['name', 'promo_code']

@admin.register(Coupon)
class CouponAdmin(admin.ModelAdmin):
    list_display = ['code', 'promotion', 'is_used', 'used_at']
    list_filter = ['is_used']
    search_fields = ['code']