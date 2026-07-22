"""
Views for reports.
"""
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Count, Q
from django.http import HttpResponse
from datetime import date, timedelta
import csv
import openpyxl

from apps.sales.models import Sale, SaleItem
from apps.purchases.models import PurchaseOrder
from apps.products.models import Product
from apps.inventory.models import StockMovement, StockItem
from apps.customers.models import Customer
from apps.suppliers.models import Supplier


@login_required
def reports_index(request):
    """Reports index page."""
    context = {'title': 'Rapports'}
    return render(request, 'reports/index.html', context)


@login_required
def sales_report(request):
    """Sales report."""
    sales = Sale.objects.select_related('customer').filter(
        status__in=['CONFIRMED', 'PAID', 'COMPLETED']
    ).order_by('-sale_date')[:100]
    
    total = sales.aggregate(total=Sum('total_amount'))['total'] or 0
    
    context = {
        'title': 'Rapport des Ventes',
        'sales': sales,
        'total': total,
        'count': sales.count(),
    }
    return render(request, 'reports/sales_report.html', context)


@login_required
def purchases_report(request):
    """Purchases report."""
    purchases = PurchaseOrder.objects.select_related('supplier').filter(
        status__in=['RECEIVED', 'PAID', 'COMPLETED']
    ).order_by('-created_at')[:100]
    
    total = purchases.aggregate(total=Sum('total_amount'))['total'] or 0
    
    context = {
        'title': 'Rapport des Achats',
        'purchases': purchases,
        'total': total,
        'count': purchases.count(),
    }
    return render(request, 'reports/purchases_report.html', context)


@login_required
def stock_report(request):
    """Stock report."""
    stock_items = StockItem.objects.select_related('product', 'warehouse').filter(quantity__gt=0)
    
    total_value = sum(item.stock_value for item in stock_items)
    
    context = {
        'title': 'Rapport de Stock',
        'stock_items': stock_items,
        'total_value': total_value,
    }
    return render(request, 'reports/stock_report.html', context)


@login_required
def export_csv(request, report_type):
    """Export report as CSV."""
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="{report_type}_{date.today()}.csv"'
    response.write('\ufeff')  # BOM for Excel UTF-8
    
    writer = csv.writer(response, delimiter=';')
    
    if report_type == 'sales':
        writer.writerow(['N° Vente', 'Date', 'Client', 'Total'])
        sales = Sale.objects.filter(status__in=['CONFIRMED', 'PAID', 'COMPLETED'])[:500]
        for sale in sales:
            writer.writerow([sale.sale_number, sale.sale_date.strftime('%d/%m/%Y'), sale.customer.full_name, float(sale.total_amount)])
    
    elif report_type == 'stock':
        writer.writerow(['Produit', 'SKU', 'Entrepôt', 'Quantité', 'Prix achat', 'Valeur'])
        items = StockItem.objects.select_related('product', 'warehouse').filter(quantity__gt=0)
        for item in items:
            writer.writerow([item.product.name, item.product.sku, item.warehouse.name, item.quantity, float(item.product.cost_price), float(item.stock_value)])
    
    return response


@login_required
def export_excel(request, report_type):
    """Export report as Excel."""
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = report_type.capitalize()
    
    if report_type == 'sales':
        ws.append(['N° Vente', 'Date', 'Client', 'Total'])
        sales = Sale.objects.filter(status__in=['CONFIRMED', 'PAID', 'COMPLETED'])[:500]
        for sale in sales:
            ws.append([sale.sale_number, sale.sale_date.strftime('%d/%m/%Y'), str(sale.customer.full_name), float(sale.total_amount)])
    
    elif report_type == 'stock':
        ws.append(['Produit', 'SKU', 'Entrepôt', 'Quantité', 'Prix achat', 'Valeur'])
        items = StockItem.objects.select_related('product', 'warehouse').filter(quantity__gt=0)
        for item in items:
            ws.append([item.product.name, item.product.sku, item.warehouse.name, item.quantity, float(item.product.cost_price), float(item.stock_value)])
    
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = f'attachment; filename="{report_type}_{date.today()}.xlsx"'
    wb.save(response)
    return response