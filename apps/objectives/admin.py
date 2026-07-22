from django.contrib import admin
from .models import SalesTarget, Leaderboard

@admin.register(SalesTarget)
class SalesTargetAdmin(admin.ModelAdmin):
    list_display = ['name', 'user', 'target_type', 'target_amount', 'achieved', 'period', 'start_date', 'end_date']
    list_filter = ['target_type', 'period']

@admin.register(Leaderboard)
class LeaderboardAdmin(admin.ModelAdmin):
    list_display = ['period', 'created_at']