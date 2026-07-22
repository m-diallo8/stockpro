from django.conf import settings
from apps.accounts.models import ModulePermission


def global_settings(request):
    """
    Context processor to add global settings and user permissions to template context.
    """
    context = {
        'APP_NAME': 'STOCKPRO',
        'APP_VERSION': '1.0.0',
        'COMPANY_NAME': 'STOCKPRO ERP',
        'CURRENCY_SYMBOL': 'FCFA',
        'CURRENCY_CODE': 'XOF',
        'ENVIRONMENT': settings.ENVIRONMENT if hasattr(settings, 'ENVIRONMENT') else 'development',
    }
    
    # Ajouter les permissions de l'utilisateur connecté
    if request.user.is_authenticated:
        context['user_perms'] = ModulePermission.get_user_permissions(request.user)
    
    return context