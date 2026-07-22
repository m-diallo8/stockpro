from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import FileResponse
from .models import DocumentFolder, Document

@login_required
def document_list(request):
    folders = DocumentFolder.objects.filter(parent=None)
    documents = Document.objects.all()[:50]
    return render(request, 'documents/document_list.html', {
        'title': 'Documents', 'folders': folders, 'documents': documents
    })

@login_required
def document_upload(request):
    if request.method == 'POST':
        doc = Document(
            title=request.POST.get('title'),
            file=request.FILES.get('file'),
            description=request.POST.get('description', ''),
            folder_id=request.POST.get('folder') or None,
            created_by=request.user
        )
        doc.save()
        messages.success(request, 'Document téléchargé avec succès !')
        return redirect('documents:list')
    folders = DocumentFolder.objects.all()
    return render(request, 'documents/document_upload.html', {'title': 'Télécharger', 'folders': folders})