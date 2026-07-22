"""
API ViewSets for STOCKPRO.
"""
from rest_framework import viewsets, permissions, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend

from apps.products.models import Product, Category, Brand, Unit
from apps.inventory.models import Warehouse, StockItem, StockMovement
from apps.sales.models import Sale, SaleItem
from apps.purchases.models import PurchaseOrder, PurchaseItem
from apps.customers.models import Customer
from apps.suppliers.models import Supplier
from apps.invoices.models import Invoice, InvoiceItem

from .serializers import (
    ProductListSerializer, ProductDetailSerializer,
    CategorySerializer, BrandSerializer, UnitSerializer,
    WarehouseSerializer, StockItemSerializer, StockMovementSerializer,
    SaleListSerializer, SaleDetailSerializer, SaleItemSerializer,
    CustomerSerializer,
    PurchaseListSerializer, PurchaseDetailSerializer,
    SupplierSerializer,
    InvoiceListSerializer, InvoiceDetailSerializer,
)

from django.shortcuts import render
from django.http import JsonResponse

def api_home(request):
    """API home page with documentation."""
    if request.content_type == 'application/json' or 'api' in request.path:
        return JsonResponse({
            'name': 'STOCKPRO API',
            'version': '1.0.0',
            'endpoints': {
                'products': '/api/products/',
                'categories': '/api/categories/',
                'brands': '/api/brands/',
                'units': '/api/units/',
                'warehouses': '/api/warehouses/',
                'stock_items': '/api/stock-items/',
                'stock_movements': '/api/stock-movements/',
                'customers': '/api/customers/',
                'sales': '/api/sales/',
                'suppliers': '/api/suppliers/',
                'purchase_orders': '/api/purchase-orders/',
                'invoices': '/api/invoices/',
                'auth': '/api/auth/login/',
            },
            'authentication': 'Token Authentication',
            'documentation': '/api/docs/',
        })
    
    return render(request, 'api/home.html', {'title': 'API STOCKPRO'})


class IsAdminOrReadOnly(permissions.BasePermission):
    """Permission : lecture pour tous, écriture pour admin/gestionnaire."""
    
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return request.user.is_authenticated
        return request.user.is_authenticated and request.user.role in ['ADMIN', 'MANAGER']


# ============================================
# PRODUCTS
# ============================================

class ProductViewSet(viewsets.ModelViewSet):
    """API endpoint for products."""
    queryset = Product.objects.select_related('category', 'brand', 'unit').all()
    permission_classes = [permissions.IsAuthenticated, IsAdminOrReadOnly]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'category', 'brand']
    search_fields = ['name', 'sku', 'barcode', 'description']
    ordering_fields = ['name', 'selling_price', 'current_stock', 'created_at']
    
    def get_serializer_class(self):
        if self.action == 'list':
            return ProductListSerializer
        return ProductDetailSerializer


class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [permissions.IsAuthenticated]


class BrandViewSet(viewsets.ModelViewSet):
    queryset = Brand.objects.all()
    serializer_class = BrandSerializer
    permission_classes = [permissions.IsAuthenticated]


class UnitViewSet(viewsets.ModelViewSet):
    queryset = Unit.objects.all()
    serializer_class = UnitSerializer
    permission_classes = [permissions.IsAuthenticated]


# ============================================
# INVENTORY
# ============================================

class WarehouseViewSet(viewsets.ModelViewSet):
    queryset = Warehouse.objects.all()
    serializer_class = WarehouseSerializer
    permission_classes = [permissions.IsAuthenticated]


class StockItemViewSet(viewsets.ModelViewSet):
    queryset = StockItem.objects.select_related('product', 'warehouse').all()
    serializer_class = StockItemSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['warehouse']
    search_fields = ['product__name', 'product__sku']


class StockMovementViewSet(viewsets.ModelViewSet):
    queryset = StockMovement.objects.select_related('product', 'warehouse').all()
    serializer_class = StockMovementSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['movement_type', 'warehouse', 'product']


# ============================================
# SALES
# ============================================

class CustomerViewSet(viewsets.ModelViewSet):
    queryset = Customer.objects.all()
    serializer_class = CustomerSerializer
    permission_classes = [permissions.IsAuthenticated]
    search_fields = ['first_name', 'last_name', 'company_name', 'phone']


class SaleViewSet(viewsets.ModelViewSet):
    queryset = Sale.objects.select_related('customer').prefetch_related('items').all()
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['status', 'sale_type']
    
    def get_serializer_class(self):
        if self.action == 'list':
            return SaleListSerializer
        return SaleDetailSerializer


# ============================================
# PURCHASES
# ============================================

class SupplierViewSet(viewsets.ModelViewSet):
    queryset = Supplier.objects.all()
    serializer_class = SupplierSerializer
    permission_classes = [permissions.IsAuthenticated]


class PurchaseOrderViewSet(viewsets.ModelViewSet):
    queryset = PurchaseOrder.objects.select_related('supplier').prefetch_related('items').all()
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['status', 'supplier']
    
    def get_serializer_class(self):
        if self.action == 'list':
            return PurchaseListSerializer
        return PurchaseDetailSerializer


# ============================================
# INVOICES
# ============================================

class InvoiceViewSet(viewsets.ModelViewSet):
    queryset = Invoice.objects.select_related('customer').prefetch_related('items').all()
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['status', 'invoice_type', 'customer']
    
    def get_serializer_class(self):
        if self.action == 'list':
            return InvoiceListSerializer
        return InvoiceDetailSerializer