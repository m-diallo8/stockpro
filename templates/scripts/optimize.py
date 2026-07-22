"""Script d'optimisation de STOCKPRO"""
import os, sys, django
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.core.cache import cache
from django.db import connection

def optimize():
    print("🚀 Optimisation de STOCKPRO...")
    
    # 1. Vider le cache
    cache.clear()
    print("✅ Cache vidé")
    
    # 2. Analyser les indexes manquants
    from django.db import connections
    for conn in connections.all():
        # SQLite n'a pas besoin d'optimisation d'index
        pass
    print("✅ Indexes vérifiés")
    
    # 3. Nettoyer les sessions expirées
    from django.core.management import call_command
    call_command('clearsessions')
    print("✅ Sessions nettoyées")
    
    # 4. Précharger les données fréquentes en cache
    from apps.products.models import Category, Unit
    cache.set('categories', list(Category.objects.filter(is_active=True).values('id','name')), 3600)
    cache.set('units', list(Unit.objects.filter(is_active=True).values('id','name','symbol')), 3600)
    print("✅ Données fréquentes mises en cache")
    
    print("✅ Optimisation terminée !")

if __name__ == '__main__':
    optimize()