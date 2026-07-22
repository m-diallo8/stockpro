"""
Models for Project Management.
"""
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.conf import settings
from apps.core.models import BaseModel


class Project(BaseModel):
    """
    Project / Projet.
    """
    class Priority(models.TextChoices):
        LOW = 'LOW', _('Basse')
        MEDIUM = 'MEDIUM', _('Moyenne')
        HIGH = 'HIGH', _('Haute')
        URGENT = 'URGENT', _('Urgente')
    
    class Status(models.TextChoices):
        PLANNED = 'PLANNED', _('Planifié')
        IN_PROGRESS = 'IN_PROGRESS', _('En cours')
        ON_HOLD = 'ON_HOLD', _('En pause')
        COMPLETED = 'COMPLETED', _('Terminé')
        CANCELLED = 'CANCELLED', _('Annulé')
    
    name = models.CharField(_("Nom du projet"), max_length=200)
    description = models.TextField(_("Description"), blank=True, null=True)
    
    priority = models.CharField(_("Priorité"), max_length=10, choices=Priority.choices, default=Priority.MEDIUM)
    status = models.CharField(_("Statut"), max_length=20, choices=Status.choices, default=Status.PLANNED)
    
    start_date = models.DateField(_("Date de début"), blank=True, null=True)
    end_date = models.DateField(_("Date de fin prévue"), blank=True, null=True)
    actual_end_date = models.DateField(_("Date de fin réelle"), blank=True, null=True)
    
    budget = models.DecimalField(_("Budget"), max_digits=15, decimal_places=2, default=0)
    spent = models.DecimalField(_("Dépensé"), max_digits=15, decimal_places=2, default=0)
    
    # Responsable
    manager = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='managed_projects',
        verbose_name=_("Chef de projet")
    )
    
    # Équipe
    team_members = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        blank=True,
        related_name='project_teams',
        verbose_name=_("Équipe")
    )
    
    progress = models.IntegerField(_("Progression (%)"), default=0)
    color = models.CharField(_("Couleur"), max_length=20, default="#2563eb")
    
    class Meta:
        verbose_name = _("Projet")
        verbose_name_plural = _("Projets")
        ordering = ['-created_at']
    
    def __str__(self):
        return self.name
    
    def update_progress(self):
        """Calculate progress based on completed tasks."""
        total = self.tasks.count()
        if total > 0:
            completed = self.tasks.filter(status='DONE').count()
            self.progress = int((completed / total) * 100)
            self.save(update_fields=['progress'])


class Milestone(BaseModel):
    """
    Milestone / Jalon.
    """
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='milestones', verbose_name=_("Projet"))
    name = models.CharField(_("Nom"), max_length=200)
    description = models.TextField(_("Description"), blank=True, null=True)
    due_date = models.DateField(_("Date d'échéance"))
    completed_date = models.DateField(_("Date de réalisation"), blank=True, null=True)
    is_completed = models.BooleanField(_("Terminé"), default=False)
    order = models.IntegerField(_("Ordre"), default=0)
    
    class Meta:
        verbose_name = _("Jalon")
        verbose_name_plural = _("Jalons")
        ordering = ['order', 'due_date']
    
    def __str__(self):
        return f"{self.project.name} - {self.name}"


class Task(BaseModel):
    """
    Task / Tâche.
    """
    class Priority(models.TextChoices):
        LOW = 'LOW', _('Basse')
        MEDIUM = 'MEDIUM', _('Moyenne')
        HIGH = 'HIGH', _('Haute')
        URGENT = 'URGENT', _('Urgente')
    
    class Status(models.TextChoices):
        TODO = 'TODO', _('À faire')
        IN_PROGRESS = 'IN_PROGRESS', _('En cours')
        REVIEW = 'REVIEW', _('En revue')
        DONE = 'DONE', _('Terminée')
        CANCELLED = 'CANCELLED', _('Annulée')
    
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='tasks', verbose_name=_("Projet"))
    milestone = models.ForeignKey(Milestone, on_delete=models.SET_NULL, null=True, blank=True, related_name='tasks', verbose_name=_("Jalon"))
    
    name = models.CharField(_("Nom"), max_length=200)
    description = models.TextField(_("Description"), blank=True, null=True)
    
    priority = models.CharField(_("Priorité"), max_length=10, choices=Priority.choices, default=Priority.MEDIUM)
    status = models.CharField(_("Statut"), max_length=15, choices=Status.choices, default=Status.TODO)
    
    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='assigned_tasks',
        verbose_name=_("Assigné à")
    )
    
    due_date = models.DateField(_("Date d'échéance"), blank=True, null=True)
    completed_date = models.DateTimeField(_("Date de réalisation"), blank=True, null=True)
    estimated_hours = models.DecimalField(_("Heures estimées"), max_digits=5, decimal_places=1, default=0)
    actual_hours = models.DecimalField(_("Heures réelles"), max_digits=5, decimal_places=1, default=0)
    
    parent_task = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='subtasks', verbose_name=_("Tâche parente"))
    order = models.IntegerField(_("Ordre"), default=0)
    
    class Meta:
        verbose_name = _("Tâche")
        verbose_name_plural = _("Tâches")
        ordering = ['order', 'due_date', '-created_at']
    
    def __str__(self):
        return f"{self.project.name} - {self.name}"
    
    def save(self, *args, **kwargs):
        is_completing = False
        if self.pk:
            old = Task.objects.filter(pk=self.pk).first()
            if old and old.status != 'DONE' and self.status == 'DONE':
                is_completing = True
        
        super().save(*args, **kwargs)
        
        # Update project progress
        self.project.update_progress()
        
        # Set completed date
        if is_completing and not self.completed_date:
            from django.utils import timezone
            self.completed_date = timezone.now()
            Task.objects.filter(pk=self.pk).update(completed_date=self.completed_date)


class TaskComment(BaseModel):
    """
    Comment on a task.
    """
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='comments', verbose_name=_("Tâche"))
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='task_comments',
        verbose_name=_("Auteur")
    )
    content = models.TextField(_("Commentaire"))
    
    class Meta:
        verbose_name = _("Commentaire")
        verbose_name_plural = _("Commentaires")
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Commentaire de {self.author.username} sur {self.task.name}"