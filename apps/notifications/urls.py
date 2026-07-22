from django.urls import path
from . import views

app_name = 'notifications'

urlpatterns = [
    path('', views.notification_list, name='list'),
    path('read/<int:pk>/', views.mark_as_read, name='mark_read'),
    path('read-all/', views.mark_all_read, name='mark_all_read'),
    path('api/unread-count/', views.get_unread_count, name='unread_count'),
    path('api/unread/', views.get_unread_notifications, name='unread_list'),
]