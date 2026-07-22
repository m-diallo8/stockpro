from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import DocumentationCategory, DocumentationArticle, VideoTutorial, FAQ

@login_required
def doc_home(request):
    """Page d'accueil de la documentation"""
    categories = DocumentationCategory.objects.prefetch_related('articles').all()
    popular_articles = DocumentationArticle.objects.filter(is_published=True).order_by('-views')[:5]
    recent_videos = VideoTutorial.objects.filter(is_published=True).order_by('-created_at')[:3]
    faqs = FAQ.objects.filter(is_published=True).order_by('order')[:5]
    
    context = {
        'title': 'Documentation & Formation',
        'categories': categories,
        'popular_articles': popular_articles,
        'recent_videos': recent_videos,
        'faqs': faqs,
    }
    return render(request, 'docs/home.html', context)

@login_required
def doc_category(request, slug):
    """Articles par catégorie"""
    category = get_object_or_404(DocumentationCategory, pk=slug) if slug.isdigit() else get_object_or_404(DocumentationCategory, name__icontains=slug.replace('-',' '))
    articles = category.articles.filter(is_published=True)
    
    context = {
        'title': category.name,
        'category': category,
        'articles': articles,
    }
    return render(request, 'docs/category.html', context)

@login_required
def doc_article(request, slug):
    """Article de documentation"""
    article = get_object_or_404(DocumentationArticle, slug=slug)
    article.views += 1
    article.save(update_fields=['views'])
    
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'helpful':
            article.helpful_count += 1
        elif action == 'not_helpful':
            article.not_helpful_count += 1
        article.save()
        return redirect('docs:article', slug=article.slug)
    
    related = DocumentationArticle.objects.filter(
        category=article.category, is_published=True
    ).exclude(pk=article.pk)[:5]
    
    context = {
        'title': article.title,
        'article': article,
        'related': related,
    }
    return render(request, 'docs/article.html', context)

@login_required
def doc_videos(request):
    """Tutoriels vidéo"""
    videos = VideoTutorial.objects.filter(is_published=True)
    beginner = videos.filter(level='BEGINNER')
    intermediate = videos.filter(level='INTERMEDIATE')
    advanced = videos.filter(level='ADVANCED')
    
    context = {
        'title': 'Tutoriels Vidéo',
        'beginner': beginner,
        'intermediate': intermediate,
        'advanced': advanced,
    }
    return render(request, 'docs/videos.html', context)

@login_required
def doc_faq(request):
    """FAQ"""
    query = request.GET.get('q', '')
    faqs = FAQ.objects.filter(is_published=True)
    
    if query:
        faqs = faqs.filter(question__icontains=query)
    
    context = {
        'title': 'Foire Aux Questions',
        'faqs': faqs,
        'query': query,
    }
    return render(request, 'docs/faq.html', context)

@login_required
def doc_search(request):
    """Recherche dans la documentation"""
    query = request.GET.get('q', '')
    results = []
    
    if query:
        articles = DocumentationArticle.objects.filter(
            title__icontains=query, is_published=True
        ) | DocumentationArticle.objects.filter(
            content__icontains=query, is_published=True
        )
        faqs = FAQ.objects.filter(
            question__icontains=query, is_published=True
        )
        
        results = {
            'articles': articles[:10],
            'faqs': faqs[:5],
        }
    
    context = {
        'title': 'Recherche',
        'query': query,
        'results': results,
    }
    return render(request, 'docs/search.html', context)