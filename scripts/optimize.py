import os, sys, django
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.core.cache import cache
from django.core.management import call_command

print("🚀 Optimisation de STOCKPRO...")
cache.clear()
print("✅ Cache vidé")
call_command('clearsessions')
print("✅ Sessions nettoyées")
print("✅ Optimisation terminée !")
