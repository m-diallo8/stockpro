from django.urls import path
from . import views

app_name = 'banking'

urlpatterns = [
    path('', views.bank_dashboard, name='dashboard'),
    path('importer/', views.import_statement, name='import'),
    path('exporter/<int:account_id>/', views.export_statement, name='export'),
]