"""
Views for product management.
"""
from django.db import models
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.db.models import Q
from django.utils.translation import gettext_lazy as _
from django.http import JsonResponse

from .models import Product, Category, Brand, Unit
from .forms import BrandForm, CategoryForm, ProductForm, UnitForm


@login_required
def product_list(request):
    """
    Display list of products with search and filters.
    """
    # Get filter parameters
    search = request.GET.get('search', '')
    category_id = request.GET.get('category', '')
    brand_id = request.GET.get('brand', '')
    status = request.GET.get('status', '')
    stock_filter = request.GET.get('stock', '')
    
    # Base queryset
    products = Product.objects.select_related('category', 'brand', 'unit').all()
    
    # Apply search
    if search:
        products = products.filter(
            Q(name__icontains=search) |
            Q(sku__icontains=search) |
            Q(barcode__icontains=search) |
            Q(description__icontains=search)
        )
    
    # Apply filters
    if category_id:
        products = products.filter(category_id=category_id)
    if brand_id:
        products = products.filter(brand_id=brand_id)
    if status:
        products = products.filter(status=status)
    if stock_filter == 'low':
        products = products.filter(current_stock__lte=models.F('min_stock'), current_stock__gt=0)
    elif stock_filter == 'out':
        products = products.filter(current_stock=0)
    elif stock_filter == 'ok':
        products = products.filter(current_stock__gt=models.F('min_stock'))
    
    # Pagination
    paginator = Paginator(products, 20)
    page = request.GET.get('page', 1)
    
    try:
        products_page = paginator.page(page)
    except PageNotAnInteger:
        products_page = paginator.page(1)
    except EmptyPage:
        products_page = paginator.page(paginator.num_pages)
    
    # Get all categories and brands for filter dropdowns
    categories = Category.objects.filter(is_active=True)
    brands = Brand.objects.filter(is_active=True)
    
    context = {
        'title': 'Produits',
        'products': products_page,
        'categories': categories,
        'brands': brands,
        'search': search,
        'selected_category': category_id,
        'selected_brand': brand_id,
        'selected_status': status,
        'selected_stock': stock_filter,
        'total_count': products.count(),
    }
    
    return render(request, 'products/product_list.html', context)


@login_required
def product_create(request):
    """
    Create a new product.
    """
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save(commit=False)
            product.created_by = request.user
            product.save()
            messages.success(request, _('Produit créé avec succès !'))
            return redirect('products:detail', pk=product.pk)
        else:
            messages.error(request, _('Veuillez corriger les erreurs ci-dessous.'))
    else:
        form = ProductForm()
    
    context = {
        'title': 'Nouveau Produit',
        'form': form,
        'is_edit': False,
    }
    
    return render(request, 'products/product_form.html', context)


@login_required
def product_edit(request, pk):
    """
    Edit an existing product.
    """
    product = get_object_or_404(Product, pk=pk)
    
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            product = form.save(commit=False)
            product.updated_by = request.user
            product.save()
            messages.success(request, _('Produit modifié avec succès !'))
            return redirect('products:detail', pk=product.pk)
        else:
            messages.error(request, _('Veuillez corriger les erreurs ci-dessous.'))
    else:
        form = ProductForm(instance=product)
    
    context = {
        'title': f'Modifier : {product.name}',
        'form': form,
        'product': product,
        'is_edit': True,
    }
    
    return render(request, 'products/product_form.html', context)


@login_required
def product_detail(request, pk):
    """
    Display product details.
    """
    product = get_object_or_404(
        Product.objects.select_related('category', 'brand', 'unit'),
        pk=pk
    )
    
    context = {
        'title': product.name,
        'product': product,
    }
    
    return render(request, 'products/product_detail.html', context)


@login_required
def product_delete(request, pk):
    """
    Delete a product.
    """
    product = get_object_or_404(Product, pk=pk)
    
    if request.method == 'POST':
        product_name = product.name
        product.delete()
        messages.success(request, _('Produit supprimé avec succès !'))
        return redirect('products:list')
    
    context = {
        'title': 'Supprimer Produit',
        'product': product,
    }
    
    return render(request, 'products/product_delete.html', context)

# ============================================
# CATEGORIES VIEWS
# ============================================

@login_required
def category_list(request):
    """
    Display list of categories.
    """
    categories = Category.objects.select_related('parent').all()
    
    context = {
        'title': 'Catégories',
        'categories': categories,
        'total_count': categories.count(),
    }
    return render(request, 'products/category_list.html', context)


@login_required
def category_create(request):
    """
    Create a new category.
    """
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            category = form.save(commit=False)
            category.created_by = request.user
            category.save()
            messages.success(request, _('Catégorie créée avec succès !'))
            return redirect('products:category_list')
        else:
            messages.error(request, _('Veuillez corriger les erreurs ci-dessous.'))
    else:
        form = CategoryForm()
    
    context = {
        'title': 'Nouvelle Catégorie',
        'form': form,
        'is_edit': False,
    }
    return render(request, 'products/category_form.html', context)


@login_required
def category_edit(request, pk):
    """
    Edit an existing category.
    """
    category = get_object_or_404(Category, pk=pk)
    
    if request.method == 'POST':
        form = CategoryForm(request.POST, instance=category)
        if form.is_valid():
            category = form.save(commit=False)
            category.updated_by = request.user
            category.save()
            messages.success(request, _('Catégorie modifiée avec succès !'))
            return redirect('products:category_list')
        else:
            messages.error(request, _('Veuillez corriger les erreurs ci-dessous.'))
    else:
        form = CategoryForm(instance=category)
    
    context = {
        'title': f'Modifier : {category.name}',
        'form': form,
        'category': category,
        'is_edit': True,
    }
    return render(request, 'products/category_form.html', context)


@login_required
def category_delete(request, pk):
    """
    Delete a category.
    """
    category = get_object_or_404(Category, pk=pk)
    
    if request.method == 'POST':
        category_name = category.name
        category.delete()
        messages.success(request, _(f'Catégorie "{category_name}" supprimée avec succès !'))
        return redirect('products:category_list')
    
    context = {
        'title': 'Supprimer Catégorie',
        'category': category,
        'product_count': category.products.count(),
    }
    return render(request, 'products/category_delete.html', context)


# ============================================
# BRANDS VIEWS
# ============================================

@login_required
def brand_list(request):
    """
    Display list of brands.
    """
    brands = Brand.objects.all()
    
    context = {
        'title': 'Marques',
        'brands': brands,
        'total_count': brands.count(),
    }
    return render(request, 'products/brand_list.html', context)


@login_required
def brand_create(request):
    """
    Create a new brand.
    """
    if request.method == 'POST':
        form = BrandForm(request.POST, request.FILES)
        if form.is_valid():
            brand = form.save(commit=False)
            brand.created_by = request.user
            brand.save()
            messages.success(request, _('Marque créée avec succès !'))
            return redirect('products:brand_list')
        else:
            messages.error(request, _('Veuillez corriger les erreurs ci-dessous.'))
    else:
        form = BrandForm()
    
    context = {
        'title': 'Nouvelle Marque',
        'form': form,
        'is_edit': False,
    }
    return render(request, 'products/brand_form.html', context)


@login_required
def brand_edit(request, pk):
    """
    Edit an existing brand.
    """
    brand = get_object_or_404(Brand, pk=pk)
    
    if request.method == 'POST':
        form = BrandForm(request.POST, request.FILES, instance=brand)
        if form.is_valid():
            brand = form.save(commit=False)
            brand.updated_by = request.user
            brand.save()
            messages.success(request, _('Marque modifiée avec succès !'))
            return redirect('products:brand_list')
        else:
            messages.error(request, _('Veuillez corriger les erreurs ci-dessous.'))
    else:
        form = BrandForm(instance=brand)
    
    context = {
        'title': f'Modifier : {brand.name}',
        'form': form,
        'brand': brand,
        'is_edit': True,
    }
    return render(request, 'products/brand_form.html', context)


@login_required
def brand_delete(request, pk):
    """
    Delete a brand.
    """
    brand = get_object_or_404(Brand, pk=pk)
    
    if request.method == 'POST':
        brand_name = brand.name
        brand.delete()
        messages.success(request, _(f'Marque "{brand_name}" supprimée avec succès !'))
        return redirect('products:brand_list')
    
    context = {
        'title': 'Supprimer Marque',
        'brand': brand,
        'product_count': brand.products.count(),
    }
    return render(request, 'products/brand_delete.html', context)


# ============================================
# UNITS VIEWS
# ============================================

@login_required
def unit_list(request):
    """
    Display list of units.
    """
    units = Unit.objects.all()
    
    context = {
        'title': 'Unités de mesure',
        'units': units,
        'total_count': units.count(),
    }
    return render(request, 'products/unit_list.html', context)


@login_required
def unit_create(request):
    """
    Create a new unit.
    """
    if request.method == 'POST':
        form = UnitForm(request.POST)
        if form.is_valid():
            unit = form.save(commit=False)
            unit.created_by = request.user
            unit.save()
            messages.success(request, _('Unité créée avec succès !'))
            return redirect('products:unit_list')
        else:
            messages.error(request, _('Veuillez corriger les erreurs ci-dessous.'))
    else:
        form = UnitForm()
    
    context = {
        'title': 'Nouvelle Unité',
        'form': form,
        'is_edit': False,
    }
    return render(request, 'products/unit_form.html', context)


@login_required
def unit_edit(request, pk):
    """
    Edit an existing unit.
    """
    unit = get_object_or_404(Unit, pk=pk)
    
    if request.method == 'POST':
        form = UnitForm(request.POST, instance=unit)
        if form.is_valid():
            unit = form.save(commit=False)
            unit.updated_by = request.user
            unit.save()
            messages.success(request, _('Unité modifiée avec succès !'))
            return redirect('products:unit_list')
        else:
            messages.error(request, _('Veuillez corriger les erreurs ci-dessous.'))
    else:
        form = UnitForm(instance=unit)
    
    context = {
        'title': f'Modifier : {unit.name}',
        'form': form,
        'unit': unit,
        'is_edit': True,
    }
    return render(request, 'products/unit_form.html', context)


@login_required
def unit_delete(request, pk):
    """
    Delete a unit.
    """
    unit = get_object_or_404(Unit, pk=pk)
    
    if request.method == 'POST':
        unit_name = unit.name
        unit.delete()
        messages.success(request, _(f'Unité "{unit_name}" supprimée avec succès !'))
        return redirect('products:unit_list')
    
    context = {
        'title': 'Supprimer Unité',
        'unit': unit,
        'product_count': unit.products.count(),
    }
    return render(request, 'products/unit_delete.html', context)