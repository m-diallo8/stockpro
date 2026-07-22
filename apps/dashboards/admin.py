from django.contrib import admin
from .models import CustomDashboard, DashboardWidget

class DashboardWidgetInline(admin.TabularInline):
    model = DashboardWidget
    extra = 1

@admin.register(CustomDashboard)
class CustomDashboardAdmin(admin.ModelAdmin):
    list_display = ['name', 'user', 'is_default', 'is_public']
    inlines = [DashboardWidgetInline]