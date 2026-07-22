from django.contrib import admin
from .models import DocumentFolder, Document

@admin.register(DocumentFolder)
class DocumentFolderAdmin(admin.ModelAdmin):
    list_display = ['name', 'parent', 'is_public', 'created_at']
    search_fields = ['name']

@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ['title', 'folder', 'file_type', 'file_size', 'version', 'is_signed', 'created_at']
    list_filter = ['is_signed', 'file_type']
    search_fields = ['title', 'description', 'tags']