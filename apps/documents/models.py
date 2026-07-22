from django.db import models
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
from apps.core.models import BaseModel

class DocumentFolder(BaseModel):
    name = models.CharField(_('Nom'), max_length=200)
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='children')
    description = models.TextField(blank=True)
    is_public = models.BooleanField(_('Public'), default=False)
    class Meta:
        verbose_name = _('Dossier')
        verbose_name_plural = _('Dossiers')
    def __str__(self): return self.name

class Document(BaseModel):
    folder = models.ForeignKey(DocumentFolder, on_delete=models.CASCADE, related_name='documents', null=True, blank=True)
    title = models.CharField(_('Titre'), max_length=200)
    file = models.FileField(_('Fichier'), upload_to='documents/%Y/%m/')
    file_type = models.CharField(_('Type'), max_length=50, blank=True)
    file_size = models.IntegerField(_('Taille (octets)'), default=0)
    description = models.TextField(blank=True)
    tags = models.CharField(_('Tags'), max_length=200, blank=True)
    version = models.IntegerField(_('Version'), default=1)
    is_signed = models.BooleanField(_('Signé'), default=False)
    signed_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, related_name='signed_documents')
    signed_date = models.DateTimeField(null=True, blank=True)
    shared_with = models.ManyToManyField('accounts.User', blank=True, related_name='shared_documents')
    class Meta:
        verbose_name = _('Document')
        verbose_name_plural = _('Documents')
    def __str__(self): return self.title
    def save(self, *args, **kwargs):
        if self.file and not self.file_size:
            self.file_size = self.file.size
        super().save(*args, **kwargs)
    def sign(self, user):
        self.is_signed = True
        self.signed_by = user
        self.signed_date = timezone.now()
        self.save()
