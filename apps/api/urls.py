from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework.authtoken.views import obtain_auth_token
from . import views

router = DefaultRouter()
router.register(r'products', views.ProductViewSet, basename='api-product')
router.register(r'categories', views.CategoryViewSet, basename='api-category')
router.register(r'brands', views.BrandViewSet, basename='api-brand')
router.register(r'units', views.UnitViewSet, basename='api-unit')
router.register(r'warehouses', views.WarehouseViewSet, basename='api-warehouse')
router.register(r'stock-items', views.StockItemViewSet, basename='api-stockitem')
router.register(r'stock-movements', views.StockMovementViewSet, basename='api-stockmovement')
router.register(r'customers', views.CustomerViewSet, basename='api-customer')
router.register(r'sales', views.SaleViewSet, basename='api-sale')
router.register(r'suppliers', views.SupplierViewSet, basename='api-supplier')
router.register(r'purchase-orders', views.PurchaseOrderViewSet, basename='api-purchase')
router.register(r'invoices', views.InvoiceViewSet, basename='api-invoice')

app_name = 'api'

urlpatterns = [
    # API Home
    path('', views.api_home, name='home'),
    
    # Router endpoints
    path('v1/', include(router.urls)),
    
    # Auth
    path('auth/login/', obtain_auth_token, name='api_token_auth'),
    path('auth/', include('rest_framework.urls', namespace='rest_framework')),
]