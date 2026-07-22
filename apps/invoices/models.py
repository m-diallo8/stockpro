"""
Models for invoice management.
"""
from decimal import Decimal

from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator
from apps.core.models import BaseModel
from apps.sales.models import Sale
from apps.customers.models import Customer


class Invoice(BaseModel):
    """
    Invoice / Facture model.
    """
    class InvoiceStatus(models.TextChoices):
        DRAFT = 'DRAFT', _('Brouillon')
        ISSUED = 'ISSUED', _('Émise')
        PAID = 'PAID', _('Payée')
        PARTIALLY_PAID = 'PARTIALLY_PAID', _('Partiellement payée')
        CANCELLED = 'CANCELLED', _('Annulée')
        OVERDUE = 'OVERDUE', _('En retard')
    
    class InvoiceType(models.TextChoices):
        INVOICE = 'INVOICE', _('Facture')
        CREDIT_NOTE = 'CREDIT_NOTE', _('Avoir')
        PROFORMA = 'PROFORMA', _('Facture proforma')
    
    # Invoice number (auto-generated)
    invoice_number = models.CharField(_("N° facture"), max_length=50, unique=True)
    invoice_type = models.CharField(_("Type"), max_length=20, choices=InvoiceType.choices, default=InvoiceType.INVOICE)
    
    # Relations
    sale = models.OneToOneField(
        Sale, on_delete=models.PROTECT, related_name='invoice',
        null=True, blank=True, verbose_name=_("Vente")
    )
    customer = models.ForeignKey(
        Customer, on_delete=models.PROTECT, related_name='invoices',
        verbose_name=_("Client")
    )
    
    # Status
    status = models.CharField(_("Statut"), max_length=25, choices=InvoiceStatus.choices, default=InvoiceStatus.DRAFT)
    
    # Dates
    invoice_date = models.DateField(_("Date de facture"))
    due_date = models.DateField(_("Date d'échéance"))
    
    # Financial
    subtotal = models.DecimalField(_("Sous-total"), max_digits=15, decimal_places=2, default=0)
    discount = models.DecimalField(_("Remise"), max_digits=15, decimal_places=2, default=0)
    tax_rate = models.DecimalField(_("Taux TVA (%)"), max_digits=5, decimal_places=2, default=18)
    tax_amount = models.DecimalField(_("TVA"), max_digits=15, decimal_places=2, default=0)
    total_amount = models.DecimalField(_("Total TTC"), max_digits=15, decimal_places=2, default=0)
    
    # Payment
    paid_amount = models.DecimalField(_("Montant payé"), max_digits=15, decimal_places=2, default=0)
    remaining_amount = models.DecimalField(_("Reste à payer"), max_digits=15, decimal_places=2, default=0)
    
    # Verification
    qr_code = models.TextField(_("QR Code vérification"), blank=True, null=True)
    verification_code = models.CharField(_("Code de vérification"), max_length=20, unique=True, blank=True)
    
    # Notes
    notes = models.TextField(_("Notes"), blank=True, null=True)
    footer_text = models.TextField(_("Texte pied de page"), blank=True, null=True)
    
    # Email tracking
    emailed_at = models.DateTimeField(_("Envoyée le"), blank=True, null=True)
    
    # Original invoice for credit notes
    original_invoice = models.ForeignKey(
        'self', on_delete=models.PROTECT, null=True, blank=True,
        related_name='credit_notes', verbose_name=_("Facture d'origine")
    )
    
    class Meta:
        verbose_name = _("Facture")
        verbose_name_plural = _("Factures")
        ordering = ['-invoice_date', '-created_at']
    
    def __str__(self):
        return f"Facture {self.invoice_number}"
    
    def save(self, *args, **kwargs):
        if not self.invoice_number:
            self.invoice_number = self._generate_invoice_number()
        if not self.verification_code:
            self.verification_code = self._generate_verification_code()
        self._calculate_totals()
        super().save(*args, **kwargs)
    
    def _generate_invoice_number(self):
        """Generate unique invoice number: FAC-YYYY-XXXXX"""
        from datetime import datetime
        year = datetime.now().year
        prefix = 'FAC'
        if self.invoice_type == 'CREDIT_NOTE':
            prefix = 'AVO'
        elif self.invoice_type == 'PROFORMA':
            prefix = 'PRO'
        
        count = Invoice.objects.filter(
            invoice_number__startswith=f'{prefix}-{year}',
            created_at__year=year
        ).count() + 1
        return f"{prefix}-{year}-{count:05d}"
    
    def _generate_verification_code(self):
        """Generate unique verification code."""
        import uuid
        return uuid.uuid4().hex[:12].upper()
    
    def _calculate_totals(self):
        """Calculate invoice totals."""
        from decimal import Decimal
        if self.pk:
            items = self.items.all()
            self.subtotal = sum(item.total_price for item in items)
            self.tax_amount = self.subtotal * (self.tax_rate / Decimal('100'))
            self.total_amount = self.subtotal - self.discount + self.tax_amount
            self.remaining_amount = self.total_amount - self.paid_amount
    
    def generate_qr_code(self):
        """Generate QR code for invoice verification."""
        import qrcode
        import base64
        from io import BytesIO
        
        # Data to encode
        data = f"INVOICE:{self.invoice_number}|CODE:{self.verification_code}|DATE:{self.invoice_date}|TOTAL:{self.total_amount}"
        
        # Generate QR code
        qr = qrcode.QRCode(version=1, box_size=4, border=2)
        qr.add_data(data)
        qr.make(fit=True)
        
        img = qr.make_image(fill_color="black", back_color="white")
        buffer = BytesIO()
        img.save(buffer, format="PNG")
        self.qr_code = base64.b64encode(buffer.getvalue()).decode()
        self.save(update_fields=['qr_code'])


class InvoiceItem(BaseModel):
    """
    Line item in an invoice.
    """
    invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE, related_name='items', verbose_name=_("Facture"))
    
    description = models.CharField(_("Description"), max_length=300)
    quantity = models.IntegerField(_("Quantité"), validators=[MinValueValidator(1)])
    unit_price = models.DecimalField(_("Prix unitaire"), max_digits=15, decimal_places=2)
    discount = models.DecimalField(_("Remise"), max_digits=15, decimal_places=2, default=0)
    total_price = models.DecimalField(_("Prix total"), max_digits=15, decimal_places=2, default=0)
    
    class Meta:
        verbose_name = _("Ligne de facture")
        verbose_name_plural = _("Lignes de facture")
    
    def __str__(self):
        return f"{self.description} x{self.quantity}"
    
    def save(self, *args, **kwargs):
        self.total_price = (self.quantity * self.unit_price) - self.discount
        super().save(*args, **kwargs)
        self.invoice._calculate_totals()
        self.invoice.save(update_fields=['subtotal', 'tax_amount', 'total_amount', 'remaining_amount'])