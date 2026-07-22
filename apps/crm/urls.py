from django.urls import path
from . import views

app_name = 'crm'

urlpatterns = [
    path('', views.crm_dashboard, name='dashboard'),
    
    # Contacts
    path('contacts/', views.contact_list, name='contact_list'),
    path('contacts/nouveau/', views.contact_create, name='contact_create'),
    
    # Opportunities
    path('opportunites/', views.opportunity_list, name='opportunity_list'),
    path('opportunites/nouvelle/', views.opportunity_create, name='opportunity_create'),
    path('opportunites/<int:pk>/', views.opportunity_detail, name='opportunity_detail'),
    
    # Activities
    path('activites/', views.activity_list, name='activity_list'),
    path('activites/nouvelle/', views.activity_create, name='activity_create'),
]