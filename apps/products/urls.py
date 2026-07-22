"""
URL configuration for products app.
"""
from django.urls import path
from . import views

app_name = 'products'

urlpatterns = [
    # Products CRUD
    path('', views.product_list, name='list'),
    path('nouveau/', views.product_create, name='create'),
    path('<int:pk>/', views.product_detail, name='detail'),
    path('<int:pk>/modifier/', views.product_edit, name='edit'),
    path('<int:pk>/supprimer/', views.product_delete, name='delete'),
    
    # Categories CRUD
    path('categories/', views.category_list, name='category_list'),
    path('categories/nouvelle/', views.category_create, name='category_create'),
    path('categories/<int:pk>/modifier/', views.category_edit, name='category_edit'),
    path('categories/<int:pk>/supprimer/', views.category_delete, name='category_delete'),
    
    # Brands CRUD
    path('marques/', views.brand_list, name='brand_list'),
    path('marques/nouvelle/', views.brand_create, name='brand_create'),
    path('marques/<int:pk>/modifier/', views.brand_edit, name='brand_edit'),
    path('marques/<int:pk>/supprimer/', views.brand_delete, name='brand_delete'),
    
    # Units CRUD
    path('unites/', views.unit_list, name='unit_list'),
    path('unites/nouvelle/', views.unit_create, name='unit_create'),
    path('unites/<int:pk>/modifier/', views.unit_edit, name='unit_edit'),
    path('unites/<int:pk>/supprimer/', views.unit_delete, name='unit_delete'),
]