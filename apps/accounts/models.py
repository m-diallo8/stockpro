"""
Models for accounts management.
Custom User model with roles and profiles.
"""
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils.translation import gettext_lazy as _
from django.core.validators import RegexValidator
import pyotp

class Company(models.Model):
    """
    Company/organization model.
    Stores company information for invoices and reports.
    """
    name = models.CharField(_("Nom de l'entreprise"), max_length=200)
    legal_form = models.CharField(_("Forme juridique"), max_length=100, blank=True, null=True)
    registration_number = models.CharField(_("Numéro RCCM"), max_length=50, blank=True, null=True)
    tax_id = models.CharField(_("Numéro fiscal"), max_length=50, blank=True, null=True)
    
    # Contact
    email = models.EmailField(_("Email"), blank=True, null=True)
    phone = models.CharField(_("Téléphone"), max_length=30, blank=True, null=True)
    website = models.URLField(_("Site web"), blank=True, null=True)
    
    # Address
    address = models.TextField(_("Adresse"), blank=True, null=True)
    city = models.CharField(_("Ville"), max_length=100, blank=True, null=True)
    country = models.CharField(_("Pays"), max_length=100, default="Mali")
    postal_code = models.CharField(_("Code postal"), max_length=20, blank=True, null=True)
    
    # Logo
    logo = models.ImageField(_("Logo"), upload_to='company/', blank=True, null=True)
    
    # Settings
    currency = models.CharField(_("Devise"), max_length=10, default="FCFA")
    currency_symbol = models.CharField(_("Symbole devise"), max_length=10, default="FCFA")
    timezone = models.CharField(_("Fuseau horaire"), max_length=50, default="Africa/Bamako")
    date_format = models.CharField(_("Format date"), max_length=20, default="d/m/Y")
    
    # Invoice settings
    invoice_prefix = models.CharField(_("Préfixe facture"), max_length=10, default="FAC-")
    invoice_start_number = models.IntegerField(_("Numéro début facture"), default=1)
    invoice_footer_text = models.TextField(_("Texte pied de facture"), blank=True, null=True)
    invoice_legal_mentions = models.TextField(_("Mentions légales facture"), blank=True, null=True)
    
    # Metadata
    is_active = models.BooleanField(_("Actif"), default=True)
    created_at = models.DateTimeField(_("Date de création"), auto_now_add=True)
    updated_at = models.DateTimeField(_("Date de modification"), auto_now=True)
    
    class Meta:
        verbose_name = _("Entreprise")
        verbose_name_plural = _("Entreprises")
        ordering = ['name']
    
    def __str__(self):
        return self.name


class User(AbstractUser):
    """
    Custom User model extending Django's AbstractUser.
    Adds role-based access control and additional fields.
    """
    class Role(models.TextChoices):
        ADMIN = 'ADMIN', _('Administrateur')
        MANAGER = 'MANAGER', _('Gestionnaire')
        CASHIER = 'CASHIER', _('Caissier')
        STOREKEEPER = 'STOREKEEPER', _('Magasinier')
        ACCOUNTANT = 'ACCOUNTANT', _('Comptable')
        SALESPERSON = 'SALESPERSON', _('Commercial')
        AUDITOR = 'AUDITOR', _('Auditeur')
        HR = 'HR', _('Responsable RH')
    
    # Additional fields
    role = models.CharField(
        _("Rôle"),
        max_length=20,
        choices=Role.choices,
        default=Role.CASHIER,
    )
    phone = models.CharField(
        _("Téléphone"),
        max_length=20,
        blank=True,
        null=True,
        validators=[
            RegexValidator(
                regex=r'^\+?[0-9]{8,15}$',
                message=_("Format de téléphone invalide.")
            )
        ]
    )
    company = models.ForeignKey(
        Company,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='users',
        verbose_name=_("Entreprise")
    )
    
    # Profile picture
    avatar = models.ImageField(_("Photo de profil"), upload_to='avatars/', blank=True, null=True)
    
    # Additional info
    job_title = models.CharField(_("Poste"), max_length=100, blank=True, null=True)
    department = models.CharField(_("Département"), max_length=100, blank=True, null=True)
    
    # Status
    is_active = models.BooleanField(_("Actif"), default=True)
    email_verified = models.BooleanField(_("Email vérifié"), default=False)
    
    # Dates
    last_login_ip = models.GenericIPAddressField(_("Dernière IP"), null=True, blank=True)
    last_password_change = models.DateTimeField(_("Dernier changement mot de passe"), null=True, blank=True)
    created_at = models.DateTimeField(_("Date de création"), auto_now_add=True)
    updated_at = models.DateTimeField(_("Date de modification"), auto_now=True)
    
    # Permissions custom
    can_manage_users = models.BooleanField(_("Peut gérer les utilisateurs"), default=False)
    can_manage_products = models.BooleanField(_("Peut gérer les produits"), default=False)
    can_manage_inventory = models.BooleanField(_("Peut gérer l'inventaire"), default=False)
    can_manage_sales = models.BooleanField(_("Peut gérer les ventes"), default=False)
    can_manage_purchases = models.BooleanField(_("Peut gérer les achats"), default=False)
    can_view_reports = models.BooleanField(_("Peut voir les rapports"), default=False)
    can_manage_accounting = models.BooleanField(_("Peut gérer la comptabilité"), default=False)
    can_export_data = models.BooleanField(_("Peut exporter les données"), default=False)
    can_use_api = models.BooleanField(_("Peut utiliser l'API"), default=False)
    
    class Meta:
        verbose_name = _("Utilisateur")
        verbose_name_plural = _("Utilisateurs")
        ordering = ['-date_joined']
        indexes = [
            models.Index(fields=['username']),
            models.Index(fields=['email']),
            models.Index(fields=['role']),
            models.Index(fields=['is_active']),
        ]
    
    def __str__(self):
        if self.get_full_name():
            return f"{self.get_full_name()} ({self.get_role_display()})"
        return f"{self.username} ({self.get_role_display()})"
    
    def save(self, *args, **kwargs):
        """Override save to set permissions based on role."""
        if not self.pk:  # Nouvel utilisateur
            self._set_permissions_by_role()
        super().save(*args, **kwargs)
        
        # Create or update groups
        self._assign_groups()
    
    def _set_permissions_by_role(self):
        """Set default permissions based on role."""
        role_permissions = {
            self.Role.ADMIN: {
                'is_staff': True,
                'is_superuser': True,
                'can_manage_users': True,
                'can_manage_products': True,
                'can_manage_inventory': True,
                'can_manage_sales': True,
                'can_manage_purchases': True,
                'can_view_reports': True,
                'can_manage_accounting': True,
                'can_export_data': True,
                'can_use_api': True,
            },
            self.Role.MANAGER: {
                'is_staff': False,  # Le manager n'accède plus à l'admin
                'is_superuser': False,
                'can_manage_products': True,
                'can_manage_inventory': True,
                'can_manage_sales': True,
                'can_manage_purchases': True,
                'can_view_reports': True,
                'can_export_data': True,
            },
            self.Role.CASHIER: {
                'is_staff': False,
                'is_superuser': False,
                'can_manage_sales': True,
            },
            self.Role.STOREKEEPER: {
                'is_staff': False,
                'is_superuser': False,
                'can_manage_inventory': True,
            },
            self.Role.ACCOUNTANT: {
                'is_staff': False,
                'is_superuser': False,
                'can_manage_accounting': True,
                'can_view_reports': True,
                'can_export_data': True,
            },
            self.Role.SALESPERSON: {
                'is_staff': False,
                'is_superuser': False,
                'can_manage_sales': True,
                'can_view_reports': True,
            },
            self.Role.AUDITOR: {
                'is_staff': False,
                'is_superuser': False,
                'can_view_reports': True,
            },
            self.Role.HR: {
                'is_staff': False,
                'is_superuser': False,
                'can_manage_users': True,
                'can_view_reports': True,
            },
        }
        
        perms = role_permissions.get(self.role, {})
        for field, value in perms.items():
            setattr(self, field, value)
    
    def _assign_groups(self):
        """Assign user to Django groups based on role."""
        from django.contrib.auth.models import Group
        
        role_group_map = {
            self.Role.ADMIN: 'Administrateurs',
            self.Role.MANAGER: 'Gestionnaires',
            self.Role.CASHIER: 'Caissiers',
            self.Role.STOREKEEPER: 'Magasiniers',
            self.Role.ACCOUNTANT: 'Comptables',
            self.Role.SALESPERSON: 'Commerciaux',
            self.Role.AUDITOR: 'Auditeurs',
            self.Role.HR: 'Responsables RH',
        }
        
        group_name = role_group_map.get(self.role)
        if group_name:
            group, created = Group.objects.get_or_create(name=group_name)
            self.groups.clear()
            self.groups.add(group)


class UserProfile(models.Model):
    """
    Extended profile information for users.
    """
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profile',
        verbose_name=_("Utilisateur")
    )
    
    # Personal information
    birth_date = models.DateField(_("Date de naissance"), null=True, blank=True)
    national_id = models.CharField(_("Numéro CNI"), max_length=50, blank=True, null=True)
    
    # Work information
    employee_id = models.CharField(_("Matricule employé"), max_length=50, blank=True, null=True)
    hire_date = models.DateField(_("Date d'embauche"), null=True, blank=True)
    salary = models.DecimalField(_("Salaire"), max_digits=12, decimal_places=2, null=True, blank=True)
    
    # Contact information
    address = models.TextField(_("Adresse"), blank=True, null=True)
    city = models.CharField(_("Ville"), max_length=100, blank=True, null=True)
    emergency_contact = models.CharField(_("Contact d'urgence"), max_length=20, blank=True, null=True)
    emergency_contact_name = models.CharField(_("Nom contact d'urgence"), max_length=100, blank=True, null=True)
    
    # Preferences
    language = models.CharField(
    _("Langue"),
    max_length=10,
    choices=[
        ('fr', 'Français'),
        ('en', 'English'),
        ('ar', 'العربية'),
        ('bam', 'Bamanankan'),
    ],
    default='fr'
    )
    theme = models.CharField(
        _("Thème"),
        max_length=10,
        choices=[('light', _('Clair')), ('dark', _('Sombre'))],
        default='light'
    )
    notifications_enabled = models.BooleanField(_("Notifications activées"), default=True)
    
    # Security
    two_factor_enabled = models.BooleanField(_("Authentification 2 facteurs"), default=False)
    last_password_change = models.DateTimeField(_("Dernier changement mot de passe"), null=True, blank=True)
    
    # Metadata
    created_at = models.DateTimeField(_("Date de création"), auto_now_add=True)
    updated_at = models.DateTimeField(_("Date de modification"), auto_now=True)
    
    class Meta:
        verbose_name = _("Profil utilisateur")
        verbose_name_plural = _("Profils utilisateurs")
    
    def __str__(self):
        return f"Profil de {self.user.username}"

class ModulePermission(models.Model):
    """
    Permissions par module et par utilisateur.
    """
    MODULES = [
        ('dashboard', 'Tableau de bord'),
        ('products', 'Produits'),
        ('categories', 'Catégories'),
        ('brands', 'Marques'),
        ('units', 'Unités'),
        ('stock', 'Stock'),
        ('warehouses', 'Entrepôts'),
        ('inventory', 'Inventaire'),
        ('sales', 'Ventes'),
        ('customers', 'Clients'),
        ('pos', 'Point de vente'),
        ('purchases', 'Achats'),
        ('suppliers', 'Fournisseurs'),
        ('invoices', 'Factures'),
        ('accounting', 'Comptabilité'),
        ('cash_register', 'Caisse'),
        ('bank', 'Banque'),
        ('reports', 'Rapports'),
        ('users', 'Utilisateurs'),
        ('company', 'Entreprise'),
        ('backup', 'Sauvegarde'),
        ('api', 'API'),
    ]
    
    ACTIONS = [
        ('view', 'Voir'),
        ('create', 'Créer'),
        ('edit', 'Modifier'),
        ('delete', 'Supprimer'),
        ('export', 'Exporter'),
    ]
    
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='module_permissions',
        verbose_name=_("Utilisateur")
    )
    module = models.CharField(_("Module"), max_length=50, choices=MODULES)
    can_view = models.BooleanField(_("Voir"), default=True)
    can_create = models.BooleanField(_("Créer"), default=False)
    can_edit = models.BooleanField(_("Modifier"), default=False)
    can_delete = models.BooleanField(_("Supprimer"), default=False)
    can_export = models.BooleanField(_("Exporter"), default=False)
    
    class Meta:
        verbose_name = _("Permission module")
        verbose_name_plural = _("Permissions modules")
        unique_together = ['user', 'module']
    
    def __str__(self):
        return f"{self.user.username} - {self.get_module_display()}"
    
    @classmethod
    def get_user_permissions(cls, user):
        """Retourne un dictionnaire des permissions par module."""
        permissions = {}
        for perm in cls.objects.filter(user=user):
            permissions[perm.module] = {
                'view': perm.can_view,
                'create': perm.can_create,
                'edit': perm.can_edit,
                'delete': perm.can_delete,
                'export': perm.can_export,
            }
        return permissions
    
    @classmethod
    def user_has_permission(cls, user, module, action='view'):
        """Vérifie si un utilisateur a une permission spécifique."""
        if user.role == 'ADMIN':
            return True
        try:
            perm = cls.objects.get(user=user, module=module)
            return getattr(perm, f'can_{action}', False)
        except cls.DoesNotExist:
            return False
    
    @classmethod
    def init_default_permissions(cls, user):
        """Initialise les permissions par défaut selon le rôle."""
        role_permissions = {
            'ADMIN': {module[0]: ['view', 'create', 'edit', 'delete', 'export'] for module in cls.MODULES},
            
            'MANAGER': {
                'dashboard': ['view'],
                'products': ['view', 'create', 'edit', 'export'],
                'categories': ['view', 'create', 'edit'],
                'brands': ['view', 'create', 'edit'],
                'units': ['view', 'create', 'edit'],
                'stock': ['view', 'create', 'edit', 'export'],
                'warehouses': ['view', 'create', 'edit'],
                'inventory': ['view', 'create', 'edit'],
                'sales': ['view', 'create', 'edit', 'export'],
                'customers': ['view', 'create', 'edit'],
                'purchases': ['view', 'create', 'edit', 'export'],
                'suppliers': ['view', 'create', 'edit'],
                'invoices': ['view', 'create', 'edit', 'export'],
                'accounting': ['view', 'create', 'edit', 'export'],
                'cash_register': ['view', 'create'],
                'bank': ['view', 'create'],
                'reports': ['view', 'export'],
                'users': ['view'],
                'company': ['view', 'edit'],
            },
            
            'CASHIER': {
                'dashboard': ['view'],
                'sales': ['view', 'create'],
                'pos': ['view', 'create'],
                'customers': ['view', 'create'],
            },
            
            'STOREKEEPER': {
                'dashboard': ['view'],
                'products': ['view'],
                'stock': ['view', 'create', 'edit'],
                'warehouses': ['view'],
                'inventory': ['view', 'create', 'edit'],
            },
            
            'ACCOUNTANT': {
                'dashboard': ['view'],
                'invoices': ['view', 'create', 'edit', 'export'],
                'accounting': ['view', 'create', 'edit', 'export'],
                'cash_register': ['view', 'create', 'edit'],
                'bank': ['view', 'create', 'edit'],
                'reports': ['view', 'export'],
            },
            
            'SALESPERSON': {
                'dashboard': ['view'],
                'sales': ['view', 'create'],
                'customers': ['view', 'create'],
                'reports': ['view'],
            },
            
            'AUDITOR': {
                'dashboard': ['view'],
                'products': ['view'],
                'stock': ['view'],
                'sales': ['view'],
                'purchases': ['view'],
                'invoices': ['view'],
                'accounting': ['view'],
                'reports': ['view', 'export'],
                'users': ['view'],
                'company': ['view'],
            },
        }
        
        perms = role_permissions.get(user.role, {})
        for module_code, actions in perms.items():
            cls.objects.update_or_create(
                user=user,
                module=module_code,
                defaults={
                    'can_view': 'view' in actions,
                    'can_create': 'create' in actions,
                    'can_edit': 'edit' in actions,
                    'can_delete': 'delete' in actions,
                    'can_export': 'export' in actions,
                }
            )

class TwoFactorAuth(models.Model):
    """Authentification à deux facteurs."""
    user = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name='two_factor'
    )
    is_enabled = models.BooleanField(_("Activé"), default=False)
    secret_key = models.CharField(_("Clé secrète"), max_length=100, blank=True)
    backup_codes = models.JSONField(_("Codes de secours"), default=list, blank=True)
    last_used_at = models.DateTimeField(_("Dernière utilisation"), null=True, blank=True)
    
    class Meta:
        verbose_name = _("Authentification 2FA")
        verbose_name_plural = _("Authentifications 2FA")
    
    def generate_secret(self):
        """Générer une clé secrète."""
        self.secret_key = pyotp.random_base32()
        self.save()
        return self.secret_key
    
    def generate_backup_codes(self, count=5):
        """Générer des codes de secours."""
        import secrets
        codes = [secrets.token_hex(4).upper() for _ in range(count)]
        self.backup_codes = codes
        self.save()
        return codes
    
    def verify_code(self, code):
        """Vérifier un code TOTP."""
        if not self.secret_key:
            return False
        
        totp = pyotp.TOTP(self.secret_key)
        return totp.verify(code)
    
    def verify_backup_code(self, code):
        """Vérifier un code de secours."""
        if code in self.backup_codes:
            self.backup_codes.remove(code)
            self.save()
            return True
        return False
    
    def get_qr_code_url(self, user):
        """Générer l'URL du QR code pour Google Authenticator."""
        if not self.secret_key:
            self.generate_secret()
        
        totp = pyotp.TOTP(self.secret_key)
        return totp.provisioning_uri(
            name=user.email or user.username,
            issuer_name='STOCKPRO'
        )