"""
Models for HR (Human Resources) management.
"""
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.conf import settings
from apps.core.models import BaseModel


class Employee(BaseModel):
    """
    Employee / Employé - extends user with HR info.
    """
    class ContractType(models.TextChoices):
        CDI = 'CDI', _('CDI')
        CDD = 'CDD', _('CDD')
        INTERIM = 'INTERIM', _('Intérim')
        STAGE = 'STAGE', _('Stage')
        CONSULTANT = 'CONSULTANT', _('Consultant')
    
    class Status(models.TextChoices):
        ACTIVE = 'ACTIVE', _('Actif')
        INACTIVE = 'INACTIVE', _('Inactif')
        SUSPENDED = 'SUSPENDED', _('Suspendu')
        TERMINATED = 'TERMINATED', _('Licencié')
        RESIGNED = 'RESIGNED', _('Démissionnaire')
    
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='employee',
        verbose_name=_("Utilisateur")
    )
    
    # Personal info
    employee_id = models.CharField(_("Matricule"), max_length=20, unique=True, blank=True)
    birth_date = models.DateField(_("Date de naissance"), blank=True, null=True)
    birth_place = models.CharField(_("Lieu de naissance"), max_length=200, blank=True, null=True)
    nationality = models.CharField(_("Nationalité"), max_length=100, default="Malienne")
    gender = models.CharField(_("Genre"), max_length=10, choices=[('M', 'Homme'), ('F', 'Femme')], blank=True, null=True)
    marital_status = models.CharField(_("Situation matrimoniale"), max_length=30, blank=True, null=True)
    children_count = models.IntegerField(_("Nombre d'enfants"), default=0)
    address = models.TextField(_("Adresse"), blank=True, null=True)
    
    # Professional info
    contract_type = models.CharField(_("Type de contrat"), max_length=20, choices=ContractType.choices, default=ContractType.CDI)
    status = models.CharField(_("Statut"), max_length=20, choices=Status.choices, default=Status.ACTIVE)
    department = models.CharField(_("Département"), max_length=100, blank=True, null=True)
    position = models.CharField(_("Poste"), max_length=200, blank=True, null=True)
    manager = models.ForeignKey(
        'self', on_delete=models.SET_NULL, null=True, blank=True,
        related_name='subordinates', verbose_name=_("Supérieur hiérarchique")
    )
    
    # Dates
    hire_date = models.DateField(_("Date d'embauche"), blank=True, null=True)
    end_date = models.DateField(_("Date de fin de contrat"), blank=True, null=True)
    
    # Salary
    base_salary = models.DecimalField(_("Salaire de base"), max_digits=12, decimal_places=2, default=0)
    bank_account = models.CharField(_("N° compte bancaire"), max_length=50, blank=True, null=True)
    bank_name = models.CharField(_("Banque"), max_length=100, blank=True, null=True)
    
    # Emergency contact
    emergency_contact_name = models.CharField(_("Contact urgence - Nom"), max_length=100, blank=True, null=True)
    emergency_contact_phone = models.CharField(_("Contact urgence - Tél"), max_length=30, blank=True, null=True)
    
    class Meta:
        verbose_name = _("Employé")
        verbose_name_plural = _("Employés")
        ordering = ['user__last_name', 'user__first_name']
    
    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username} ({self.employee_id or 'N/A'})"
    
    def save(self, *args, **kwargs):
        if not self.employee_id:
            self.employee_id = self._generate_employee_id()
        super().save(*args, **kwargs)
    
    def _generate_employee_id(self):
        import uuid
        return f"EMP-{uuid.uuid4().hex[:6].upper()}"


class Leave(BaseModel):
    """
    Leave request / Demande de congé.
    """
    class LeaveType(models.TextChoices):
        ANNUAL = 'ANNUAL', _('Congé annuel')
        SICK = 'SICK', _('Maladie')
        MATERNITY = 'MATERNITY', _('Maternité')
        PATERNITY = 'PATERNITY', _('Paternité')
        UNPAID = 'UNPAID', _('Sans solde')
        OTHER = 'OTHER', _('Autre')
    
    class LeaveStatus(models.TextChoices):
        PENDING = 'PENDING', _('En attente')
        APPROVED = 'APPROVED', _('Approuvé')
        REJECTED = 'REJECTED', _('Refusé')
        CANCELLED = 'CANCELLED', _('Annulé')
    
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='leaves', verbose_name=_("Employé"))
    leave_type = models.CharField(_("Type de congé"), max_length=20, choices=LeaveType.choices)
    status = models.CharField(_("Statut"), max_length=20, choices=LeaveStatus.choices, default=LeaveStatus.PENDING)
    
    start_date = models.DateField(_("Date de début"))
    end_date = models.DateField(_("Date de fin"))
    total_days = models.IntegerField(_("Nombre de jours"), default=0)
    
    reason = models.TextField(_("Motif"), blank=True, null=True)
    
    # Approval
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='approved_leaves', verbose_name=_("Approuvé par")
    )
    approved_date = models.DateTimeField(_("Date d'approbation"), blank=True, null=True)
    
    class Meta:
        verbose_name = _("Demande de congé")
        verbose_name_plural = _("Demandes de congés")
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.employee} - {self.get_leave_type_display()} ({self.start_date} au {self.end_date})"
    
    def save(self, *args, **kwargs):
        if self.start_date and self.end_date:
            self.total_days = (self.end_date - self.start_date).days + 1
        super().save(*args, **kwargs)


class Attendance(BaseModel):
    """
    Attendance / Présence.
    """
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='attendances', verbose_name=_("Employé"))
    date = models.DateField(_("Date"))
    check_in = models.TimeField(_("Heure d'arrivée"), blank=True, null=True)
    check_out = models.TimeField(_("Heure de départ"), blank=True, null=True)
    status = models.CharField(_("Statut"), max_length=20, 
        choices=[('PRESENT', 'Présent'), ('ABSENT', 'Absent'), ('LATE', 'En retard'), ('HALF_DAY', 'Demi-journée')],
        default='PRESENT')
    notes = models.TextField(_("Notes"), blank=True, null=True)
    
    class Meta:
        verbose_name = _("Présence")
        verbose_name_plural = _("Présences")
        unique_together = ['employee', 'date']
        ordering = ['-date']
    
    def __str__(self):
        return f"{self.employee} - {self.date}"


class PerformanceReview(BaseModel):
    """
    Performance review / Évaluation.
    """
    class Rating(models.TextChoices):
        EXCELLENT = 'EXCELLENT', _('Excellent')
        GOOD = 'GOOD', _('Bon')
        AVERAGE = 'AVERAGE', _('Moyen')
        BELOW = 'BELOW', _('Insuffisant')
        POOR = 'POOR', _('Mauvais')
    
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='reviews', verbose_name=_("Employé"))
    reviewer = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='given_reviews', verbose_name=_("Évaluateur")
    )
    
    review_date = models.DateField(_("Date d'évaluation"))
    period_start = models.DateField(_("Période début"), blank=True, null=True)
    period_end = models.DateField(_("Période fin"), blank=True, null=True)
    
    overall_rating = models.CharField(_("Note globale"), max_length=20, choices=Rating.choices, default=Rating.GOOD)
    strengths = models.TextField(_("Points forts"), blank=True, null=True)
    improvements = models.TextField(_("Points à améliorer"), blank=True, null=True)
    goals = models.TextField(_("Objectifs"), blank=True, null=True)
    comments = models.TextField(_("Commentaires"), blank=True, null=True)
    
    class Meta:
        verbose_name = _("Évaluation")
        verbose_name_plural = _("Évaluations")
        ordering = ['-review_date']
    
    def __str__(self):
        return f"Évaluation {self.employee} - {self.review_date}"