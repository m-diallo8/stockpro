from django.contrib import admin
from .models import Contact, Opportunity, Activity

@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    list_display = ['first_name', 'last_name', 'customer', 'position', 'email', 'phone', 'is_primary']
    list_filter = ['is_primary']
    search_fields = ['first_name', 'last_name', 'email', 'customer__first_name']

@admin.register(Opportunity)
class OpportunityAdmin(admin.ModelAdmin):
    list_display = ['title', 'customer', 'stage', 'amount', 'probability', 'assigned_to', 'expected_close_date']
    list_filter = ['stage']
    search_fields = ['title', 'customer__first_name']

@admin.register(Activity)
class ActivityAdmin(admin.ModelAdmin):
    list_display = ['subject', 'activity_type', 'customer', 'status', 'due_date', 'assigned_to']
    list_filter = ['activity_type', 'status']
    search_fields = ['subject', 'customer__first_name']