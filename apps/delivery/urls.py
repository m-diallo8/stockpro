from django.urls import path
from . import views

app_name = 'delivery'

urlpatterns = [
    path('', views.delivery_list, name='list'),
    path('nouvelle/', views.delivery_create, name='create'),
    path('zones/', views.zone_list, name='zone_list'),
    path('zones/nouvelle/', views.zone_create, name='zone_create'),
    path('tournees/', views.tour_list, name='tour_list'),
]