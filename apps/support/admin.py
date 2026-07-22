from django.contrib import admin
from .models import Ticket, TicketReply, KnowledgeArticle

class TicketReplyInline(admin.TabularInline):
    model = TicketReply
    extra = 0

@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ['subject', 'customer', 'priority', 'status', 'assigned_to', 'sla_deadline', 'created_at']
    list_filter = ['status', 'priority', 'category']
    search_fields = ['subject', 'description', 'customer__first_name']
    inlines = [TicketReplyInline]

@admin.register(KnowledgeArticle)
class KnowledgeArticleAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'is_published', 'views']
    list_filter = ['is_published', 'category']
    search_fields = ['title', 'content']