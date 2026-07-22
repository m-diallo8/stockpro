from django.urls import path
from . import views

app_name = 'accounting'

urlpatterns = [
    path('', views.accounting_dashboard, name='dashboard'),
    path('journal/', views.journal_list, name='journal_list'),
    path('journal/nouveau/', views.journal_create, name='journal_create'),
    path('journal/<int:pk>/', views.journal_detail, name='journal_detail'),
    path('grand-livre/', views.general_ledger, name='general_ledger'),
    path('balance/', views.trial_balance, name='trial_balance'),
    path('caisse/', views.cash_register, name='cash_register'),
    path('banque/', views.bank_list, name='bank_list'),
    path('compte-resultat/', views.income_statement, name='income_statement'),
    path('bilan/', views.balance_sheet, name='balance_sheet'),
]