from django.urls import path
from . import views

app_name = 'docs'

urlpatterns = [
    path('', views.doc_home, name='home'),
    path('categorie/<slug:slug>/', views.doc_category, name='category'),
    path('article/<slug:slug>/', views.doc_article, name='article'),
    path('videos/', views.doc_videos, name='videos'),
    path('faq/', views.doc_faq, name='faq'),
    path('recherche/', views.doc_search, name='search'),
]