from django.urls import path
from . import views

app_name = 'workflow'

urlpatterns = [
    path('', views.workflow_list, name='list'),
    path('regles/', views.rule_list, name='rule_list'),
]