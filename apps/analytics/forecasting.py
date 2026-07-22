"""Module Prévisions et Machine Learning"""
from django.db.models import Sum, Avg
from datetime import date, timedelta
import math
from django.db import models

class SalesForecast:
    """Prévisions de ventes"""
    
    @staticmethod
    def simple_moving_average(product_id=None, days=7):
        """Moyenne mobile simple"""
        from apps.sales.models import SaleItem
        
        today = date.today()
        since = today - timedelta(days=days*2)
        
        sales = SaleItem.objects.filter(
            sale__sale_date__date__gte=since,
            sale__status__in=['CONFIRMED', 'PAID', 'COMPLETED']
        )
        
        if product_id:
            sales = sales.filter(product_id=product_id)
        
        daily_totals = []
        for i in range(days):
            day = today - timedelta(days=i+1)
            day_sales = sales.filter(sale__sale_date__date=day).aggregate(
                total=Sum('quantity')
            )['total'] or 0
            daily_totals.append(day_sales)
        
        if daily_totals:
            average = sum(daily_totals) / len(daily_totals)
            forecast = average * 1.1  # +10% de marge
            return round(forecast)
        return 0
    
    @staticmethod
    def abc_analysis():
        """Analyse ABC des produits"""
        from apps.sales.models import SaleItem
        
        products = SaleItem.objects.values('product__name', 'product__id').annotate(
            total_revenue=Sum('total_price'),
            total_quantity=Sum('quantity')
        ).order_by('-total_revenue')
        
        total_revenue = sum(p['total_revenue'] for p in products)
        
        result = []
        cumulative = 0
        
        for p in products:
            cumulative += p['total_revenue']
            percentage = (p['total_revenue'] / total_revenue * 100) if total_revenue > 0 else 0
            cumulative_percentage = (cumulative / total_revenue * 100) if total_revenue > 0 else 0
            
            if cumulative_percentage <= 80:
                category = 'A'
            elif cumulative_percentage <= 95:
                category = 'B'
            else:
                category = 'C'
            
            result.append({
                'product_name': p['product__name'],
                'revenue': p['total_revenue'],
                'quantity': p['total_quantity'],
                'percentage': round(percentage, 1),
                'category': category
            })
        
        return result
    
    @staticmethod
    def suggest_reorder():
        """Suggérer des réapprovisionnements"""
        from apps.inventory.models import StockItem
        
        items = StockItem.objects.select_related('product').filter(quantity__lte=models.F('min_quantity'))
        
        suggestions = []
        for item in items:
            daily_sales = SalesForecast.simple_moving_average(item.product_id, days=30)
            days_until_stockout = item.quantity / daily_sales if daily_sales > 0 else 999
            
            suggestions.append({
                'product': item.product.name,
                'current_stock': item.quantity,
                'min_stock': item.min_quantity,
                'daily_sales': daily_sales,
                'days_until_stockout': round(days_until_stockout, 1),
                'suggested_order': max(item.min_quantity * 2 - item.quantity, 0),
                'urgency': 'HIGH' if days_until_stockout < 7 else 'MEDIUM'
            })
        
        return suggestions