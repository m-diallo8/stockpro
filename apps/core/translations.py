"""Module Multi-langues"""
from django.utils.translation import gettext as _, activate, get_language
from django.conf import settings

LANGUAGES = [
    ('fr', 'Français'),
    ('en', 'English'),
    ('ar', 'العربية'),
    ('bam', 'Bamanankan'),
]

class TranslationService:
    """Service de traduction"""
    
    @staticmethod
    def set_user_language(request, lang_code):
        """Définir la langue de l'utilisateur"""
        if lang_code in dict(LANGUAGES):
            request.session['language'] = lang_code
            activate(lang_code)
            if request.user.is_authenticated:
                request.user.profile.language = lang_code
                request.user.profile.save()
    
    @staticmethod
    def get_user_language(request):
        """Obtenir la langue de l'utilisateur"""
        if request.user.is_authenticated:
            try:
                return request.user.profile.language
            except:
                pass
        return request.session.get('language', settings.LANGUAGE_CODE)
    
    @staticmethod
    def get_available_languages():
        return LANGUAGES