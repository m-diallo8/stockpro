from django.urls import path
from . import views

app_name = 'purchases'

urlpatterns = [
    # Suppliers
    path('fournisseurs/', views.supplier_list, name='supplier_list'),
    path('fournisseurs/nouveau/', views.supplier_create, name='supplier_create'),
    path('fournisseurs/<int:pk>/modifier/', views.supplier_edit, name='supplier_edit'),
    
    # Purchase Orders
    path('', views.purchase_list, name='purchase_list'),
    path('nouvelle/', views.purchase_create, name='purchase_create'),
    path('<int:pk>/', views.purchase_detail, name='purchase_detail'),
    path('<int:pk>/ajouter-produit/', views.purchase_add_item, name='purchase_add_item'),
    path('<int:pk>/reception/', views.purchase_receive, name='purchase_receive'),
    path('<int:pk>/paiement/', views.purchase_payment, name='purchase_payment'),
]