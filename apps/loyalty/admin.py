from django.contrib import admin
from .models import LoyaltyProgram, LoyaltyCard, LoyaltyTransaction

@admin.register(LoyaltyProgram)
class LoyaltyProgramAdmin(admin.ModelAdmin):
    list_display = ['name', 'points_per_fcfa', 'minimum_points_redeem', 'is_active']

@admin.register(LoyaltyCard)
class LoyaltyCardAdmin(admin.ModelAdmin):
    list_display = ['card_number', 'customer', 'program', 'points_balance', 'tier']
    list_filter = ['tier']
    search_fields = ['card_number', 'customer__first_name']

@admin.register(LoyaltyTransaction)
class LoyaltyTransactionAdmin(admin.ModelAdmin):
    list_display = ['card', 'transaction_type', 'points', 'amount', 'created_at']
    list_filter = ['transaction_type']