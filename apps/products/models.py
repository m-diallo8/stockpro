"""
Models for product management.
"""
from decimal import Decimal
import uuid
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator
from apps.core.models import BaseModel


class Category(BaseModel):
    """
    Product categories with optional parent for subcategories.
    """
    name = models.CharField(_("Nom"), max_length=100, unique=True)
    slug = models.SlugField(_("Slug"), max_length=120, unique=True)
    description = models.TextField(_("Description"), blank=True, null=True)
    parent = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='subcategories',
        verbose_name=_("Catégorie parente")
    )
    icon = models.CharField(_("Icône Bootstrap"), max_length=50, blank=True, null=True,
                           help_text=_("Ex: bi-box, bi-cart, bi-tools"))
    is_active = models.BooleanField(_("Actif"), default=True)
    
    class Meta:
        verbose_name = _("Catégorie")
        verbose_name_plural = _("Catégories")
        ordering = ['name']
    
    def __str__(self):
        if self.parent:
            return f"{self.parent.name} > {self.name}"
        return self.name
    
    def get_full_path(self):
        """Return full category path."""
        if self.parent:
            return f"{self.parent.get_full_path()} > {self.name}"
        return self.name


class Brand(BaseModel):
    """
    Product brands/manufacturers.
    """
    name = models.CharField(_("Nom"), max_length=100, unique=True)
    slug = models.SlugField(_("Slug"), max_length=120, unique=True)
    description = models.TextField(_("Description"), blank=True, null=True)
    logo = models.ImageField(_("Logo"), upload_to='brands/', blank=True, null=True)
    website = models.URLField(_("Site web"), blank=True, null=True)
    is_active = models.BooleanField(_("Actif"), default=True)
    
    class Meta:
        verbose_name = _("Marque")
        verbose_name_plural = _("Marques")
        ordering = ['name']
    
    def __str__(self):
        return self.name


class Unit(BaseModel):
    """
    Units of measurement.
    """
    class UnitType(models.TextChoices):
        PIECE = 'PIECE', _('Pièce')
        WEIGHT = 'WEIGHT', _('Poids')
        VOLUME = 'VOLUME', _('Volume')
        LENGTH = 'LENGTH', _('Longueur')
        SURFACE = 'SURFACE', _('Surface')
        PACK = 'PACK', _('Pack')
        OTHER = 'OTHER', _('Autre')
    
    name = models.CharField(_("Nom"), max_length=50, unique=True)
    symbol = models.CharField(_("Symbole"), max_length=10)
    type = models.CharField(
        _("Type d'unité"),
        max_length=20,
        choices=UnitType.choices,
        default=UnitType.PIECE
    )
    is_active = models.BooleanField(_("Actif"), default=True)
    
    class Meta:
        verbose_name = _("Unité")
        verbose_name_plural = _("Unités")
        ordering = ['name']
    
    def __str__(self):
        return f"{self.name} ({self.symbol})"


class Product(BaseModel):
    """
    Main product model.
    """
    class ProductStatus(models.TextChoices):
        ACTIVE = 'ACTIVE', _('Actif')
        INACTIVE = 'INACTIVE', _('Inactif')
        DISCONTINUED = 'DISCONTINUED', _('Arrêté')
        OUT_OF_STOCK = 'OUT_OF_STOCK', _('En rupture')
    
    class TaxRate(models.TextChoices):
        TAX_0 = '0', _('0% - Exonéré')
        TAX_5 = '5', _('5%')
        TAX_10 = '10', _('10%')
        TAX_18 = '18', _('18% - TVA standard')
    
    # Identifiers
    sku = models.CharField(
        _("SKU"),
        max_length=50,
        unique=True,
        help_text=_("Code unique du produit (généré automatiquement si vide)")
    )
    barcode = models.CharField(
        _("Code-barres"),
        max_length=100,
        unique=True,
        blank=True,
        null=True,
        help_text=_("Code EAN-13 ou CODE-128")
    )
    
    # Basic info
    name = models.CharField(_("Nom du produit"), max_length=200)
    slug = models.SlugField(_("Slug"), max_length=250, unique=True)
    description = models.TextField(_("Description"), blank=True, null=True)
    short_description = models.CharField(_("Description courte"), max_length=300, blank=True, null=True)
    
    # Relations
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='products',
        verbose_name=_("Catégorie")
    )
    brand = models.ForeignKey(
        Brand,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='products',
        verbose_name=_("Marque")
    )
    unit = models.ForeignKey(
        Unit,
        on_delete=models.PROTECT,
        related_name='products',
        verbose_name=_("Unité")
    )
    
    # Pricing
    cost_price = models.DecimalField(
        _("Prix d'achat"),
        max_digits=15,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0)]
    )
    selling_price = models.DecimalField(
        _("Prix de vente"),
        max_digits=15,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0)]
    )
    wholesale_price = models.DecimalField(
        _("Prix de gros"),
        max_digits=15,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0)],
        blank=True,
        null=True
    )
    tax_rate = models.CharField(
        _("Taux de TVA"),
        max_length=5,
        choices=TaxRate.choices,
        default=TaxRate.TAX_18
    )
    
    # Discount
    max_discount = models.DecimalField(
        _("Remise maximale (%)"),
        max_digits=5,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0)]
    )
    
    # Stock management
    min_stock = models.IntegerField(_("Stock minimum"), default=0)
    max_stock = models.IntegerField(_("Stock maximum"), default=100)
    current_stock = models.IntegerField(_("Stock actuel"), default=0)
    alert_stock = models.BooleanField(_("Alerte stock"), default=False)
    
    # Physical attributes
    weight = models.DecimalField(
        _("Poids (kg)"),
        max_digits=10,
        decimal_places=3,
        blank=True,
        null=True
    )
    length = models.DecimalField(
        _("Longueur (cm)"),
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True
    )
    width = models.DecimalField(
        _("Largeur (cm)"),
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True
    )
    height = models.DecimalField(
        _("Hauteur (cm)"),
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True
    )
    
    # Image
    image = models.ImageField(
        _("Image principale"),
        upload_to='products/',
        blank=True,
        null=True,
        help_text=_("Format recommandé : 800x800px, max 2MB")
    )
    
    # Status
    status = models.CharField(
        _("Statut"),
        max_length=20,
        choices=ProductStatus.choices,
        default=ProductStatus.ACTIVE
    )
    is_featured = models.BooleanField(_("Produit vedette"), default=False)
    
    # Metadata
    seo_keywords = models.CharField(_("Mots-clés SEO"), max_length=300, blank=True, null=True)
    internal_notes = models.TextField(_("Notes internes"), blank=True, null=True)
    
    class Meta:
        verbose_name = _("Produit")
        verbose_name_plural = _("Produits")
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['sku']),
            models.Index(fields=['barcode']),
            models.Index(fields=['name']),
            models.Index(fields=['category']),
            models.Index(fields=['status']),
        ]
    
    def __str__(self):
        return f"{self.name} ({self.sku})"
    
    def save(self, *args, **kwargs):
        """Override save to auto-generate SKU and slug."""
        if not self.sku:
            self.sku = self._generate_sku()
        if not self.slug:
            self.slug = self._generate_slug()
        
        # Update alert status
        self.alert_stock = self.current_stock <= self.min_stock
        
        super().save(*args, **kwargs)
    
    def _generate_sku(self):
        """Generate a unique SKU."""
        prefix = "PROD"
        if self.category:
            prefix = self.category.name[:4].upper().replace(' ', '')
        
        unique_id = uuid.uuid4().hex[:8].upper()
        sku = f"{prefix}-{unique_id}"
        
        # Ensure uniqueness
        while Product.objects.filter(sku=sku).exists():
            unique_id = uuid.uuid4().hex[:8].upper()
            sku = f"{prefix}-{unique_id}"
        
        return sku
    
    def _generate_slug(self):
        """Generate a unique slug."""
        from django.utils.text import slugify
        
        base_slug = slugify(self.name)
        slug = base_slug
        counter = 1
        
        while Product.objects.filter(slug=slug).exists():
            slug = f"{base_slug}-{counter}"
            counter += 1
        
        return slug
    
    @property
    def margin(self):
        """Calculate profit margin."""
        if self.selling_price and self.cost_price:
            return self.selling_price - self.cost_price
        return 0
    
    @property
    def margin_percentage(self):
        """Calculate margin percentage."""
        if self.selling_price and self.cost_price and self.selling_price > 0:
            return ((self.selling_price - self.cost_price) / self.selling_price) * 100
        return 0
    
    @property
    def is_low_stock(self):
        """Check if stock is low."""
        return self.current_stock <= self.min_stock
    
    @property
    def is_out_of_stock(self):
        """Check if out of stock."""
        return self.current_stock <= 0
    
    @property
    def stock_value(self):
        """Calculate total stock value."""
        return self.current_stock * self.cost_price
    
    @property
    def price_with_tax(self):
        """Calculate price including tax."""
        tax = Decimal(self.tax_rate) / 100
        return self.selling_price * (1 + tax)
    
    def get_image_url(self):
        """Return image URL or placeholder."""
        if self.image:
            return self.image.url
        return '/static/img/no-image.png'


class ProductImage(BaseModel):
    """
    Additional product images.
    """
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='images',
        verbose_name=_("Produit")
    )
    image = models.ImageField(_("Image"), upload_to='products/gallery/')
    caption = models.CharField(_("Légende"), max_length=200, blank=True, null=True)
    is_primary = models.BooleanField(_("Image principale"), default=False)
    order = models.IntegerField(_("Ordre"), default=0)
    
    class Meta:
        verbose_name = _("Image produit")
        verbose_name_plural = _("Images produits")
        ordering = ['order', '-created_at']
    
    def __str__(self):
        return f"Image {self.id} - {self.product.name}"