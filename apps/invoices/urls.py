from django.urls import path
from . import views

app_name = 'invoices'

urlpatterns = [
    path('', views.invoice_list, name='invoice_list'),
    path('nouvelle/', views.invoice_create, name='invoice_create'),
    path('<int:pk>/', views.invoice_detail, name='invoice_detail'),
    path('<int:pk>/ajouter-article/', views.invoice_add_item, name='invoice_add_item'),
    path('<int:pk>/emettre/', views.invoice_issue, name='invoice_issue'),
    path('<int:pk>/pdf/', views.invoice_pdf, name='invoice_pdf'),
]