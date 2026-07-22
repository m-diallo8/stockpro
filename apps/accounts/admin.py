from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, UserProfile, Company, ModulePermission

class UserProfileInline(admin.StackedInline):
    model = UserProfile
    can_delete = False
    verbose_name = 'Profil'
    verbose_name_plural = 'Profils'

class ModulePermissionInline(admin.TabularInline):
    model = ModulePermission
    extra = 0
    fields = ['module', 'can_view', 'can_create', 'can_edit', 'can_delete', 'can_export']

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ['username', 'email', 'first_name', 'last_name', 'role', 'is_active', 'date_joined']
    list_filter = ['role', 'is_active', 'is_staff']
    search_fields = ['username', 'email', 'first_name', 'last_name', 'phone']
    ordering = ['-date_joined']
    inlines = [UserProfileInline, ModulePermissionInline]
    
    fieldsets = UserAdmin.fieldsets + (
        ('Informations supplémentaires', {
            'fields': ('role', 'phone', 'company', 'avatar', 'job_title', 'department',
                      'can_manage_users', 'can_manage_products', 'can_manage_inventory',
                      'can_manage_sales', 'can_manage_purchases', 'can_view_reports',
                      'can_manage_accounting', 'can_export_data', 'can_use_api')
        }),
    )
    
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Informations supplémentaires', {
            'fields': ('role', 'phone', 'company')
        }),
    )

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'language', 'theme', 'notifications_enabled']
    list_filter = ['language', 'theme']

@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = ['name', 'city', 'country', 'currency', 'is_active']
    search_fields = ['name', 'city']

@admin.register(ModulePermission)
class ModulePermissionAdmin(admin.ModelAdmin):
    list_display = ['user', 'module', 'can_view', 'can_create', 'can_edit', 'can_delete', 'can_export']
    list_filter = ['module']
    search_fields = ['user__username', 'user__email']