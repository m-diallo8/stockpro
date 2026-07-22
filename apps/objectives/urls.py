from django.urls import path
from . import views

app_name = 'objectives'

urlpatterns = [
    path('', views.target_list, name='list'),
    path('nouveau/', views.target_create, name='create'),
]