"""
Serializers for STOCKPRO API.
"""
from rest_framework import serializers
from apps.products.models import Product, Category, Brand, Unit
from apps.inventory.models import Warehouse, StockItem, StockMovement
from apps.sales.models import Sale, SaleItem
from apps.purchases.models import PurchaseOrder, PurchaseItem
from apps.customers.models import Customer
from apps.suppliers.models import Supplier
from apps.invoices.models import Invoice, InvoiceItem
from apps.accounts.models import User


# ============================================
# PRODUCTS
# ============================================

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = '__all__'


class BrandSerializer(serializers.ModelSerializer):
    class Meta:
        model = Brand
        fields = '__all__'


class UnitSerializer(serializers.ModelSerializer):
    class Meta:
        model = Unit
        fields = '__all__'


class ProductListSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)
    brand_name = serializers.CharField(source='brand.name', read_only=True)
    unit_name = serializers.CharField(source='unit.name', read_only=True)
    
    class Meta:
        model = Product
        fields = [
            'id', 'sku', 'barcode', 'name', 'slug',
            'category', 'category_name', 'brand', 'brand_name',
            'unit', 'unit_name',
            'cost_price', 'selling_price', 'tax_rate',
            'current_stock', 'min_stock', 'max_stock',
            'status', 'image', 'is_featured',
            'created_at', 'updated_at'
        ]


class ProductDetailSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    brand = BrandSerializer(read_only=True)
    unit = UnitSerializer(read_only=True)
    
    class Meta:
        model = Product
        fields = '__all__'


# ============================================
# INVENTORY
# ============================================

class WarehouseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Warehouse
        fields = '__all__'


class StockItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    product_sku = serializers.CharField(source='product.sku', read_only=True)
    warehouse_name = serializers.CharField(source='warehouse.name', read_only=True)
    
    class Meta:
        model = StockItem
        fields = [
            'id', 'product', 'product_name', 'product_sku',
            'warehouse', 'warehouse_name',
            'quantity', 'min_quantity', 'max_quantity',
            'location', 'stock_value',
            'created_at', 'updated_at'
        ]


class StockMovementSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    warehouse_name = serializers.CharField(source='warehouse.name', read_only=True)
    movement_type_display = serializers.CharField(source='get_movement_type_display', read_only=True)
    
    class Meta:
        model = StockMovement
        fields = [
            'id', 'product', 'product_name',
            'warehouse', 'warehouse_name',
            'movement_type', 'movement_type_display',
            'quantity', 'unit_price', 'reference',
            'description', 'created_at'
        ]


# ============================================
# SALES
# ============================================

class CustomerSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(read_only=True)
    
    class Meta:
        model = Customer
        fields = '__all__'


class SaleItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    
    class Meta:
        model = SaleItem
        fields = ['id', 'product', 'product_name', 'quantity', 'unit_price', 'discount', 'total_price']


class SaleListSerializer(serializers.ModelSerializer):
    customer_name = serializers.CharField(source='customer.full_name', read_only=True)
    
    class Meta:
        model = Sale
        fields = [
            'id', 'sale_number', 'sale_type',
            'customer', 'customer_name',
            'status', 'sale_date',
            'subtotal', 'discount', 'total_amount',
            'paid_amount', 'remaining_amount'
        ]


class SaleDetailSerializer(serializers.ModelSerializer):
    customer = CustomerSerializer(read_only=True)
    items = SaleItemSerializer(many=True, read_only=True)
    
    class Meta:
        model = Sale
        fields = '__all__'


# ============================================
# PURCHASES
# ============================================

class SupplierSerializer(serializers.ModelSerializer):
    class Meta:
        model = Supplier
        fields = '__all__'


class PurchaseItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    
    class Meta:
        model = PurchaseItem
        fields = ['id', 'product', 'product_name', 'quantity', 'received_quantity', 'unit_price', 'total_price']


class PurchaseListSerializer(serializers.ModelSerializer):
    supplier_name = serializers.CharField(source='supplier.company_name', read_only=True)
    
    class Meta:
        model = PurchaseOrder
        fields = [
            'id', 'order_number', 'supplier', 'supplier_name',
            'status', 'order_date', 'expected_date',
            'total_amount', 'paid_amount', 'remaining_amount'
        ]


class PurchaseDetailSerializer(serializers.ModelSerializer):
    supplier = SupplierSerializer(read_only=True)
    items = PurchaseItemSerializer(many=True, read_only=True)
    
    class Meta:
        model = PurchaseOrder
        fields = '__all__'


# ============================================
# INVOICES
# ============================================

class InvoiceItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = InvoiceItem
        fields = ['id', 'description', 'quantity', 'unit_price', 'discount', 'total_price']


class InvoiceListSerializer(serializers.ModelSerializer):
    customer_name = serializers.CharField(source='customer.full_name', read_only=True)
    
    class Meta:
        model = Invoice
        fields = [
            'id', 'invoice_number', 'invoice_type',
            'customer', 'customer_name',
            'status', 'invoice_date', 'due_date',
            'total_amount', 'paid_amount', 'remaining_amount'
        ]


class InvoiceDetailSerializer(serializers.ModelSerializer):
    customer = CustomerSerializer(read_only=True)
    items = InvoiceItemSerializer(many=True, read_only=True)
    
    class Meta:
        model = Invoice
        fields = '__all__'


# ============================================
# USER (pour application mobile)
# ============================================

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'role', 'phone']