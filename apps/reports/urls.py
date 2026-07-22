from django.urls import path
from . import views

app_name = 'reports'

urlpatterns = [
    path('', views.reports_index, name='index'),
    path('ventes/', views.sales_report, name='sales_report'),
    path('achats/', views.purchases_report, name='purchases_report'),
    path('stock/', views.stock_report, name='stock_report'),
    path('export/csv/<str:report_type>/', views.export_csv, name='export_csv'),
    path('export/excel/<str:report_type>/', views.export_excel, name='export_excel'),
]