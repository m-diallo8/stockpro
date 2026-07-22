"""
Import/Export de produits en CSV/Excel.
"""
import csv
import io
from django.http import HttpResponse
import openpyxl
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import Product, Category, Brand, Unit


@login_required
def import_products(request):
    """Importer des produits depuis un fichier CSV ou Excel."""
    if request.method == 'POST' and request.FILES.get('file'):
        file = request.FILES['file']
        filename = file.name.lower()
        
        try:
            if filename.endswith('.csv'):
                products = _import_from_csv(file)
            elif filename.endswith('.xlsx') or filename.endswith('.xls'):
                products = _import_from_excel(file)
            else:
                messages.error(request, 'Format de fichier non supporté. Utilisez CSV ou Excel.')
                return redirect('products:import')
            
            success_count = 0
            error_count = 0
            
            for product_data in products:
                try:
                    _create_product(product_data, request.user)
                    success_count += 1
                except Exception as e:
                    error_count += 1
            
            messages.success(request, f'{success_count} produit(s) importé(s) avec succès. {error_count} erreur(s).')
            return redirect('products:list')
            
        except Exception as e:
            messages.error(request, f'Erreur lors de l\'importation: {str(e)}')
    
    return render(request, 'products/import_products.html', {'title': 'Importer des produits'})


def _import_from_csv(file):
    """Parser un fichier CSV."""
    file_data = file.read().decode('utf-8-sig')
    reader = csv.DictReader(io.StringIO(file_data), delimiter=';')
    return list(reader)


def _import_from_excel(file):
    """Parser un fichier Excel."""
    wb = openpyxl.load_workbook(file)
    ws = wb.active
    headers = [cell.value for cell in ws[1]]
    products = []
    
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row[0]:
            product_data = dict(zip(headers, row))
            products.append(product_data)
    
    return products


def _create_product(data, user):
    """Créer un produit à partir des données importées."""
    from django.utils.text import slugify
    
    # Catégorie
    category = None
    if data.get('category'):
        category, _ = Category.objects.get_or_create(name=data['category'])
    
    # Marque
    brand = None
    if data.get('brand'):
        brand, _ = Brand.objects.get_or_create(name=data['brand'])
    
    # Unité
    unit = None
    if data.get('unit'):
        unit, _ = Unit.objects.get_or_create(name=data['unit'], defaults={'symbol': data.get('unit', 'pc'), 'type': 'PIECE'})
    
    product = Product(
        name=data.get('name', 'Produit sans nom'),
        category=category,
        brand=brand,
        unit=unit,
        cost_price=float(data.get('cost_price', 0)),
        selling_price=float(data.get('selling_price', 0)),
        barcode=data.get('barcode', ''),
        current_stock=int(data.get('stock', 0)),
        min_stock=int(data.get('min_stock', 0)),
        max_stock=int(data.get('max_stock', 100)),
        description=data.get('description', ''),
        created_by=user,
    )
    product.save()
    return product


@login_required
def export_products_csv(request):
    """Exporter les produits en CSV."""
    import csv
    from django.http import HttpResponse
    
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="produits_stockpro.csv"'
    response.write('\ufeff')  # BOM pour Excel
    
    writer = csv.writer(response, delimiter=';')
    writer.writerow(['name', 'sku', 'barcode', 'category', 'brand', 'unit', 
                     'cost_price', 'selling_price', 'stock', 'min_stock', 'max_stock', 'description'])
    
    products = Product.objects.select_related('category', 'brand', 'unit').all()
    for p in products:
        writer.writerow([
            p.name, p.sku, p.barcode or '',
            p.category.name if p.category else '',
            p.brand.name if p.brand else '',
            p.unit.name if p.unit else '',
            p.cost_price, p.selling_price,
            p.current_stock, p.min_stock, p.max_stock,
            p.description or ''
        ])
    
    return response


@login_required
def export_products_excel(request):
    """Exporter les produits en Excel."""
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment
    
    wb = Workbook()
    ws = wb.active
    ws.title = "Produits"
    
    # En-têtes
    headers = ['Nom', 'SKU', 'Code-barres', 'Catégorie', 'Marque', 'Unité',
               'Prix achat', 'Prix vente', 'Stock', 'Stock min', 'Stock max', 'Description']
    
    header_font = Font(bold=True, color='FFFFFF')
    header_fill = PatternFill(start_color='2563EB', end_color='2563EB', fill_type='solid')
    
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal='center')
    
    # Données
    products = Product.objects.select_related('category', 'brand', 'unit').all()
    for row, p in enumerate(products, 2):
        ws.cell(row=row, column=1, value=p.name)
        ws.cell(row=row, column=2, value=p.sku)
        ws.cell(row=row, column=3, value=p.barcode or '')
        ws.cell(row=row, column=4, value=p.category.name if p.category else '')
        ws.cell(row=row, column=5, value=p.brand.name if p.brand else '')
        ws.cell(row=row, column=6, value=p.unit.name if p.unit else '')
        ws.cell(row=row, column=7, value=float(p.cost_price))
        ws.cell(row=row, column=8, value=float(p.selling_price))
        ws.cell(row=row, column=9, value=p.current_stock)
        ws.cell(row=row, column=10, value=p.min_stock)
        ws.cell(row=row, column=11, value=p.max_stock)
        ws.cell(row=row, column=12, value=p.description or '')
    
    # Ajuster la largeur des colonnes
    for col in range(1, 13):
        ws.column_dimensions[openpyxl.utils.get_column_letter(col)].width = 15
    
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = 'attachment; filename="produits_stockpro.xlsx"'
    wb.save(response)
    return response