"""
Middleware pour l'authentification 2FA.
"""
from django.shortcuts import redirect
from django.urls import reverse
from django.contrib import messages


class TwoFactorMiddleware:
    """Redirige vers la vérification 2FA si activée."""
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        if request.user.is_authenticated:
            # URLs exemptées de 2FA
            exempt_urls = [
                reverse('accounts:login'),
                reverse('accounts:logout'),
                reverse('accounts:verify_2fa'),
                reverse('accounts:setup_2fa'),
                '/static/',
                '/media/',
            ]
            
            current_path = request.path
            
            # Vérifier si 2FA est requis
            if not any(current_path.startswith(url) for url in exempt_urls):
                try:
                    two_factor = request.user.two_factor
                    if two_factor.is_enabled:
                        # Vérifier si 2FA a été validé dans la session
                        if not request.session.get('2fa_verified'):
                            return redirect('accounts:verify_2fa')
                except:
                    pass
        
        return self.get_response(request)