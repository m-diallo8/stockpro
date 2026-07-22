"""
Core models for STOCKPRO.
Provides base functionality used by all other apps.
"""
from django.db import models
from django.utils import timezone
from django.conf import settings


class BaseModel(models.Model):
    """
    Abstract base model that provides common fields for all models.
    Uses AUTH_USER_MODEL to support custom user models.
    """
    created_at = models.DateTimeField(
        default=timezone.now,
        verbose_name="Date de création",
        editable=False
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="Date de modification"
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="%(class)s_created",
        verbose_name="Créé par"
    )
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="%(class)s_updated",
        verbose_name="Modifié par"
    )

    class Meta:
        abstract = True
        ordering = ['-created_at']