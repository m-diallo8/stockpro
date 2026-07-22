"""Modèles pour la documentation et la formation"""
from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import BaseModel

class DocumentationCategory(BaseModel):
    """Catégorie de documentation"""
    name = models.CharField(_("Nom"), max_length=200)
    icon = models.CharField(_("Icône Bootstrap"), max_length=50, default="bi-book")
    description = models.TextField(_("Description"), blank=True)
    order = models.IntegerField(_("Ordre"), default=0)
    
    class Meta:
        verbose_name = _("Catégorie documentation")
        verbose_name_plural = _("Catégories documentation")
        ordering = ['order', 'name']
    
    def __str__(self): return self.name

class DocumentationArticle(BaseModel):
    """Article de documentation"""
    category = models.ForeignKey(DocumentationCategory, on_delete=models.CASCADE, related_name='articles')
    title = models.CharField(_("Titre"), max_length=200)
    slug = models.SlugField(_("Slug"), max_length=250, unique=True)
    content = models.TextField(_("Contenu"))
    excerpt = models.TextField(_("Extrait"), blank=True)
    icon = models.CharField(_("Icône"), max_length=50, default="bi-file-text")
    order = models.IntegerField(_("Ordre"), default=0)
    is_published = models.BooleanField(_("Publié"), default=True)
    views = models.IntegerField(_("Vues"), default=0)
    helpful_count = models.IntegerField(_("Utile"), default=0)
    not_helpful_count = models.IntegerField(_("Pas utile"), default=0)
    
    class Meta:
        verbose_name = _("Article documentation")
        verbose_name_plural = _("Articles documentation")
        ordering = ['order', 'title']
    
    def __str__(self): return self.title

class VideoTutorial(BaseModel):
    """Tutoriel vidéo"""
    LEVELS = [('BEGINNER','Débutant'),('INTERMEDIATE','Intermédiaire'),('ADVANCED','Avancé')]
    
    title = models.CharField(_("Titre"), max_length=200)
    description = models.TextField(_("Description"), blank=True)
    video_url = models.URLField(_("URL Vidéo"), blank=True)
    embed_code = models.TextField(_("Code embed"), blank=True)
    duration = models.CharField(_("Durée"), max_length=20, blank=True)
    level = models.CharField(_("Niveau"), max_length=20, choices=LEVELS, default='BEGINNER')
    module = models.CharField(_("Module concerné"), max_length=100, blank=True)
    order = models.IntegerField(_("Ordre"), default=0)
    is_published = models.BooleanField(_("Publié"), default=True)
    views = models.IntegerField(_("Vues"), default=0)
    
    class Meta:
        verbose_name = _("Tutoriel vidéo")
        verbose_name_plural = _("Tutoriels vidéo")
        ordering = ['order', 'title']
    
    def __str__(self): return self.title

class FAQ(BaseModel):
    """Foire Aux Questions"""
    question = models.CharField(_("Question"), max_length=300)
    answer = models.TextField(_("Réponse"))
    category = models.CharField(_("Catégorie"), max_length=100, blank=True)
    order = models.IntegerField(_("Ordre"), default=0)
    is_published = models.BooleanField(_("Publiée"), default=True)
    helpful_count = models.IntegerField(_("Utile"), default=0)
    
    class Meta:
        verbose_name = _("FAQ")
        verbose_name_plural = _("FAQs")
        ordering = ['order', '-created_at']
    
    def __str__(self): return self.question