"""
URL configuration for inventory app.
"""
from django.urls import path
from . import views

app_name = 'inventory'

urlpatterns = [
    # Warehouses
    path('entrepots/', views.warehouse_list, name='warehouse_list'),
    path('entrepots/nouveau/', views.warehouse_create, name='warehouse_create'),
    path('entrepots/<int:pk>/modifier/', views.warehouse_edit, name='warehouse_edit'),
    
    # Stock
    path('', views.stock_list, name='stock_list'),
    path('entree/', views.stock_entry, name='stock_entry'),
    path('sortie/', views.stock_exit, name='stock_exit'),
    path('transfert/', views.stock_transfer, name='stock_transfer'),
    path('ajustement/', views.stock_adjustment, name='stock_adjustment'),
    
    # Movements
    path('mouvements/', views.movement_list, name='movement_list'),
    
    # Valuation
    path('valorisation/', views.stock_valuation, name='stock_valuation'),
]