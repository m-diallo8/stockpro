"""
URL configuration for STOCKPRO project.
"""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include
from django.views.generic import TemplateView

urlpatterns = [
    # Admin Django
    path('admin/', admin.site.urls),
    # Dashboard (page d'accueil)
    path('', include('apps.dashboard.urls')),
    # Authentication
    path('accounts/', include('apps.accounts.urls')),
    # Products
    path('products/', include('apps.products.urls')),
    # Inventory
    path('inventory/', include('apps.inventory.urls')),
    # Purchases
    path('purchases/', include('apps.purchases.urls')),
    # Sales
    path('sales/', include('apps.sales.urls')),
    # Invoices
    path('invoices/', include('apps.invoices.urls')),
    # Accounting
    path('accounting/', include('apps.accounting.urls')),
    # Reports
    path('reports/', include('apps.reports.urls')),
    # Notifications
    path('notifications/', include('apps.notifications.urls')),
    # API
    path('api/', include('apps.api.urls')),
    # CRM
    path('crm/', include('apps.crm.urls')),
    # HR
    path('hr/', include('apps.hr.urls')),
    # Projects
    path('projects/', include('apps.projects.urls')),

    path('offline/', TemplateView.as_view(template_name='offline.html'), name='offline'),
    path('stores/', include('apps.stores.urls')),
    path('delivery/', include('apps.delivery.urls')),
    path('production/', include('apps.production.urls')),
    path('support/', include('apps.support.urls')),
    path('assets/', include('apps.assets.urls')),
    path('documents/', include('apps.documents.urls')),
    path('banking/', include('apps.banking.urls')),
    path('dashboards/', include('apps.dashboards.urls')),
    path('objectives/', include('apps.objectives.urls')),
    path('workflow/', include('apps.workflow.urls')),
    path('docs/', include('apps.docs.urls')),
    path('analytics/', include('apps.analytics.urls')),
]

# Debug toolbar
if settings.DEBUG:
    try:
        import debug_toolbar
        urlpatterns += [
            path('__debug__/', include(debug_toolbar.urls)),
        ]
    except ImportError:
        pass
    
    # Serve media files in development
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

# Custom error handlers
handler404 = 'apps.core.views.error_404'
handler500 = 'apps.core.views.error_500'
handler403 = 'apps.core.views.error_403'