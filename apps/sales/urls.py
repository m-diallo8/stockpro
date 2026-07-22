from django.urls import path
from . import views

app_name = 'sales'

urlpatterns = [
    # Customers
    path('clients/', views.customer_list, name='customer_list'),
    path('clients/nouveau/', views.customer_create, name='customer_create'),
    path('clients/<int:pk>/modifier/', views.customer_edit, name='customer_edit'),
    
    # POS
    path('pos/', views.sale_pos, name='pos'),
    
    # Sales
    path('', views.sale_list, name='sale_list'),
    path('nouvelle/', views.sale_create, name='sale_create'),
    path('<int:pk>/', views.sale_detail, name='sale_detail'),
    path('<int:pk>/ajouter-produit/', views.sale_add_item, name='sale_add_item'),
    path('<int:pk>/confirmer/', views.sale_confirm, name='sale_confirm'),
    path('<int:pk>/paiement/', views.sale_payment, name='sale_payment'),
]