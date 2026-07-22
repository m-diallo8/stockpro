"""
Système d'alertes intelligentes.
Détection d'anomalies et alertes avancées.
"""
from django.db.models import Sum, Avg, Count
from django.utils import timezone
from datetime import timedelta, date
import logging
from django.db import models

logger = logging.getLogger(__name__)


class SmartAlertService:
    """Service d'alertes intelligentes."""
    
    @staticmethod
    def detect_unusual_sales(threshold_percent=50):
        """Détecter des ventes inhabituelles."""
        from apps.sales.models import Sale
        
        today = date.today()
        yesterday = today - timedelta(days=1)
        last_week_same_day = today - timedelta(days=7)
        
        # Ventes d'aujourd'hui
        today_sales = Sale.objects.filter(
            sale_date__date=today
        ).aggregate(total=Sum('total_amount'))['total'] or 0
        
        # Moyenne des 7 derniers jours
        last_week_sales = Sale.objects.filter(
            sale_date__date__gte=today - timedelta(days=7),
            sale_date__date__lt=today
        ).aggregate(avg=Avg('total_amount'), count=Count('id'))
        
        avg_sales = last_week_sales['avg'] or 0
        
        if avg_sales > 0:
            variation = ((today_sales - avg_sales) / avg_sales) * 100
            
            if abs(variation) > threshold_percent:
                direction = "hausse" if variation > 0 else "baisse"
                return {
                    'alert': True,
                    'message': f"Ventes inhabituelles : {direction} de {abs(variation):.0f}% par rapport à la moyenne",
                    'today': today_sales,
                    'average': avg_sales,
                    'variation': variation
                }
        
        return {'alert': False}
    
    @staticmethod
    def detect_low_stock_products():
        """Détecter les produits en stock critique."""
        from apps.inventory.models import StockItem
        
        critical_items = StockItem.objects.filter(
            quantity__lte=models.F('min_quantity'),
            quantity__gt=0
        ).select_related('product', 'warehouse')
        
        alerts = []
        for item in critical_items:
            alerts.append({
                'product': item.product.name,
                'warehouse': item.warehouse.name,
                'current': item.quantity,
                'minimum': item.min_quantity,
                'urgency': 'HIGH' if item.quantity <= item.min_quantity / 2 else 'MEDIUM'
            })
        
        return alerts
    
    @staticmethod
    def detect_unpaid_invoices():
        """Détecter les factures en retard."""
        from apps.invoices.models import Invoice
        
        overdue = Invoice.objects.filter(
            status__in=['ISSUED', 'PARTIALLY_PAID'],
            due_date__lt=date.today()
        ).select_related('customer')
        
        alerts = []
        for invoice in overdue:
            days_overdue = (date.today() - invoice.due_date).days
            alerts.append({
                'invoice': invoice.invoice_number,
                'customer': invoice.customer.full_name,
                'amount': invoice.remaining_amount,
                'days_overdue': days_overdue,
                'urgency': 'HIGH' if days_overdue > 30 else 'MEDIUM'
            })
        
        return alerts
    
    @staticmethod
    def detect_fast_moving_products(days=7):
        """Détecter les produits qui se vendent rapidement."""
        from apps.sales.models import SaleItem
        
        since = date.today() - timedelta(days=days)
        
        fast_movers = SaleItem.objects.filter(
            sale__sale_date__date__gte=since
        ).values('product__name').annotate(
            total_qty=Sum('quantity'),
            total_revenue=Sum('total_price')
        ).order_by('-total_qty')[:10]
        
        return list(fast_movers)
    
    @staticmethod
    def run_all_checks():
        """Exécuter toutes les vérifications."""
        alerts = {
            'unusual_sales': SmartAlertService.detect_unusual_sales(),
            'low_stock': SmartAlertService.detect_low_stock_products(),
            'unpaid_invoices': SmartAlertService.detect_unpaid_invoices(),
            'fast_movers': SmartAlertService.detect_fast_moving_products(),
            'timestamp': timezone.now().isoformat(),
        }
        return alerts