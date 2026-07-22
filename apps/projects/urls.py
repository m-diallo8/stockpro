from django.urls import path
from . import views

app_name = 'projects'

urlpatterns = [
    path('', views.project_dashboard, name='dashboard'),
    
    # Projects
    path('projets/', views.project_list, name='project_list'),
    path('projets/nouveau/', views.project_create, name='project_create'),
    path('projets/<int:pk>/', views.project_detail, name='project_detail'),
    
    # Tasks
    path('projets/<int:project_pk>/taches/nouvelle/', views.task_create, name='task_create'),
    path('taches/<int:pk>/', views.task_detail, name='task_detail'),
    path('taches/<int:pk>/statut/', views.task_update_status, name='task_update_status'),
    
    # Milestones
    path('projets/<int:project_pk>/jalons/nouveau/', views.milestone_create, name='milestone_create'),
]