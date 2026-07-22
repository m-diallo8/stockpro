"""
Views for HR module.
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
from datetime import date

from .models import Employee, Leave, Attendance, PerformanceReview


@login_required
def hr_dashboard(request):
    """HR Dashboard."""
    employees = Employee.objects.filter(status='ACTIVE')
    total_employees = employees.count()
    
    pending_leaves = Leave.objects.filter(status='PENDING').count()
    
    today = date.today()
    today_attendance = Attendance.objects.filter(date=today).count()
    
    context = {
        'title': 'RH - Dashboard',
        'total_employees': total_employees,
        'pending_leaves': pending_leaves,
        'today_attendance': today_attendance,
        'employees': employees[:10],
    }
    return render(request, 'hr/dashboard.html', context)


# ============================================
# EMPLOYEES
# ============================================

@login_required
def employee_list(request):
    employees = Employee.objects.select_related('user').all()
    context = {'title': 'Employés', 'employees': employees}
    return render(request, 'hr/employee_list.html', context)


@login_required
def employee_detail(request, pk):
    employee = get_object_or_404(Employee.objects.select_related('user', 'manager'), pk=pk)
    leaves = employee.leaves.all()[:10]
    reviews = employee.reviews.all()[:5]
    
    context = {
        'title': str(employee),
        'employee': employee,
        'leaves': leaves,
        'reviews': reviews,
    }
    return render(request, 'hr/employee_detail.html', context)


# ============================================
# LEAVES
# ============================================

@login_required
def leave_list(request):
    leaves = Leave.objects.select_related('employee').all()
    context = {'title': 'Congés', 'leaves': leaves}
    return render(request, 'hr/leave_list.html', context)


@login_required
def leave_create(request):
    if request.method == 'POST':
        leave = Leave(
            employee_id=request.POST.get('employee'),
            leave_type=request.POST.get('leave_type'),
            start_date=request.POST.get('start_date'),
            end_date=request.POST.get('end_date'),
            reason=request.POST.get('reason', ''),
            created_by=request.user,
        )
        leave.save()
        messages.success(request, _('Demande de congé créée.'))
        return redirect('hr:leave_list')
    
    employees = Employee.objects.filter(status='ACTIVE')
    return render(request, 'hr/leave_form.html', {
        'title': 'Nouvelle Demande de Congé',
        'employees': employees,
    })


@login_required
def leave_approve(request, pk):
    leave = get_object_or_404(Leave, pk=pk)
    leave.status = 'APPROVED'
    leave.approved_by = request.user
    leave.approved_date = timezone.now()
    leave.save()
    messages.success(request, _('Congé approuvé.'))
    return redirect('hr:leave_list')


@login_required
def leave_reject(request, pk):
    leave = get_object_or_404(Leave, pk=pk)
    leave.status = 'REJECTED'
    leave.save()
    messages.info(request, _('Congé refusé.'))
    return redirect('hr:leave_list')


# ============================================
# ATTENDANCE
# ============================================

@login_required
def attendance_list(request):
    today = date.today()
    attendances = Attendance.objects.filter(date=today).select_related('employee')
    context = {
        'title': 'Présences du jour',
        'attendances': attendances,
        'today': today,
    }
    return render(request, 'hr/attendance_list.html', context)


@login_required
def attendance_mark(request):
    """Mark attendance for today."""
    if request.method == 'POST':
        employee_ids = request.POST.getlist('employees')
        for emp_id in employee_ids:
            Attendance.objects.get_or_create(
                employee_id=emp_id,
                date=date.today(),
                defaults={'status': 'PRESENT', 'created_by': request.user}
            )
        messages.success(request, _('Présences enregistrées.'))
        return redirect('hr:attendance_list')
    
    employees = Employee.objects.filter(status='ACTIVE')
    return render(request, 'hr/attendance_mark.html', {
        'title': 'Marquer les présences',
        'employees': employees,
    })


# ============================================
# PERFORMANCE
# ============================================

@login_required
def review_list(request):
    reviews = PerformanceReview.objects.select_related('employee', 'reviewer').all()
    context = {'title': 'Évaluations', 'reviews': reviews}
    return render(request, 'hr/review_list.html', context)


@login_required
def review_create(request):
    if request.method == 'POST':
        review = PerformanceReview(
            employee_id=request.POST.get('employee'),
            reviewer=request.user,
            review_date=request.POST.get('review_date'),
            overall_rating=request.POST.get('overall_rating'),
            strengths=request.POST.get('strengths', ''),
            improvements=request.POST.get('improvements', ''),
            goals=request.POST.get('goals', ''),
            comments=request.POST.get('comments', ''),
            created_by=request.user,
        )
        review.save()
        messages.success(request, _('Évaluation créée.'))
        return redirect('hr:review_list')
    
    employees = Employee.objects.filter(status='ACTIVE')
    return render(request, 'hr/review_form.html', {
        'title': 'Nouvelle Évaluation',
        'employees': employees,
    })