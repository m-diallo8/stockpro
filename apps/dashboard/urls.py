from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.index, name='index'),
    path('backup/', views.backup_database, name='backup'),
    path('restore/', views.restore_database, name='restore'),
]