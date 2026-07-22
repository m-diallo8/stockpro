"""Utilitaires d'optimisation des requêtes"""
from django.db import connection, reset_queries
from django.conf import settings
import time
import functools
from django.db import models
from django.db.models import (
    Sum,      # Somme
    Count,    # Comptage
    Avg,      # Moyenne
    Max,      # Maximum
    Min,      # Minimum
    Q,        # Requêtes complexes
    F,        # Références aux champs
    Value,    # Valeurs littérales
)

def count_queries(func):
    """Décorateur pour compter les requêtes SQL"""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        reset_queries()
        start = time.time()
        result = func(*args, **kwargs)
        elapsed = time.time() - start
        count = len(connection.queries)
        if settings.DEBUG:
            print(f"[DB] {func.__name__}: {count} requêtes en {elapsed:.3f}s")
        return result
    return wrapper


class QueryOptimizer:
    """Optimiseur de requêtes"""
    
    @staticmethod
    def get_user_with_permissions(user_id):
        """Récupérer un utilisateur avec ses permissions en une seule requête"""
        from apps.accounts.models import User
        return User.objects.select_related('company', 'profile').prefetch_related('module_permissions').get(pk=user_id)
    
    @staticmethod
    def get_dashboard_data():
        """Récupérer toutes les données du dashboard en un minimum de requêtes"""
        from apps.sales.models import Sale
        from apps.inventory.models import StockItem
        from apps.products.models import Product
        from django.utils import timezone
        from datetime import date
        
        today = date.today()
        month_start = today.replace(day=1)
        
        # Une seule requête pour les ventes du jour et du mois
        sales_data = Sale.objects.filter(
            status__in=['CONFIRMED', 'PAID', 'COMPLETED']
        ).aggregate(
            today_total=Sum('total_amount', filter=models.Q(sale_date__date=today)),
            today_count=Count('id', filter=models.Q(sale_date__date=today)),
            month_total=Sum('total_amount', filter=models.Q(sale_date__date__gte=month_start)),
            month_count=Count('id', filter=models.Q(sale_date__date__gte=month_start)),
        )
        
        return sales_data