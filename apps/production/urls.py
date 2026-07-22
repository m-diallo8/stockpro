from django.urls import path
from . import views

app_name = 'production'

urlpatterns = [
    path('nomenclatures/', views.bom_list, name='bom_list'),
    path('ordres/', views.mo_list, name='mo_list'),
    path('ordres/nouveau/', views.mo_create, name='mo_create'),
    path('ordres/<int:pk>/', views.mo_detail, name='mo_detail'),
]