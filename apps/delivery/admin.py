from django.contrib import admin
from .models import DeliveryZone, Delivery, DeliveryTour

@admin.register(DeliveryZone)
class DeliveryZoneAdmin(admin.ModelAdmin):
    list_display = ['name', 'fee', 'estimated_days', 'is_active']
    list_filter = ['is_active']

@admin.register(Delivery)
class DeliveryAdmin(admin.ModelAdmin):
    list_display = ['tracking_number', 'sale', 'zone', 'status', 'scheduled_date', 'contact_name']
    list_filter = ['status']
    search_fields = ['tracking_number', 'contact_name', 'contact_phone']

@admin.register(DeliveryTour)
class DeliveryTourAdmin(admin.ModelAdmin):
    list_display = ['driver', 'date', 'status']
    list_filter = ['status', 'date']