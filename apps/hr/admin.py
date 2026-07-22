from django.contrib import admin
from .models import Employee, Leave, Attendance, PerformanceReview

@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ['employee_id', 'user', 'position', 'department', 'contract_type', 'status', 'hire_date']
    list_filter = ['status', 'contract_type', 'department']
    search_fields = ['employee_id', 'user__first_name', 'user__last_name', 'position']

@admin.register(Leave)
class LeaveAdmin(admin.ModelAdmin):
    list_display = ['employee', 'leave_type', 'start_date', 'end_date', 'total_days', 'status']
    list_filter = ['leave_type', 'status']
    search_fields = ['employee__user__first_name', 'employee__user__last_name']

@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ['employee', 'date', 'check_in', 'check_out', 'status']
    list_filter = ['status', 'date']
    search_fields = ['employee__user__first_name']

@admin.register(PerformanceReview)
class PerformanceReviewAdmin(admin.ModelAdmin):
    list_display = ['employee', 'reviewer', 'review_date', 'overall_rating']
    list_filter = ['overall_rating', 'review_date']
    search_fields = ['employee__user__first_name']