from django.urls import path
from . import views

app_name = 'stores'

urlpatterns = [
    path('', views.store_list, name='list'),
    path('nouvelle/', views.store_create, name='create'),
    path('<int:pk>/', views.store_detail, name='detail'),
    path('transferts/', views.transfer_list, name='transfer_list'),
    path('transferts/nouveau/', views.transfer_create, name='transfer_create'),
]