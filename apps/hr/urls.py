from django.urls import path
from . import views

app_name = 'hr'

urlpatterns = [
    path('', views.hr_dashboard, name='dashboard'),
    
    # Employees
    path('employes/', views.employee_list, name='employee_list'),
    path('employes/<int:pk>/', views.employee_detail, name='employee_detail'),
    
    # Leaves
    path('conges/', views.leave_list, name='leave_list'),
    path('conges/nouveau/', views.leave_create, name='leave_create'),
    path('conges/<int:pk>/approuver/', views.leave_approve, name='leave_approve'),
    path('conges/<int:pk>/refuser/', views.leave_reject, name='leave_reject'),
    
    # Attendance
    path('presences/', views.attendance_list, name='attendance_list'),
    path('presences/marquer/', views.attendance_mark, name='attendance_mark'),
    
    # Reviews
    path('evaluations/', views.review_list, name='review_list'),
    path('evaluations/nouvelle/', views.review_create, name='review_create'),
]