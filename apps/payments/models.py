"""
Models for mobile payment integration.
"""
from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import BaseModel


class MobilePaymentConfig(models.Model):
    """Configuration des passerelles de paiement mobile."""
    
    PROVIDERS = [
        ('ORANGE_MONEY', 'Orange Money'),
        ('WAVE', 'Wave'),
        ('MTN_MOBILE_MONEY', 'MTN Mobile Money'),
        ('MOOV_MONEY', 'Moov Money'),
    ]
    
    provider = models.CharField(_("Fournisseur"), max_length=30, choices=PROVIDERS, unique=True)
    is_active = models.BooleanField(_("Actif"), default=True)
    api_key = models.CharField(_("Clé API"), max_length=200, blank=True, null=True)
    api_secret = models.CharField(_("Secret API"), max_length=200, blank=True, null=True)
    merchant_id = models.CharField(_("ID Marchand"), max_length=100, blank=True, null=True)
    callback_url = models.URLField(_("URL de callback"), blank=True, null=True)
    
    class Meta:
        verbose_name = _("Configuration paiement mobile")
        verbose_name_plural = _("Configurations paiement mobile")
    
    def __str__(self):
        return self.get_provider_display()


class MobilePaymentTransaction(BaseModel):
    """Transactions de paiement mobile."""
    
    STATUS_CHOICES = [
        ('PENDING', _('En attente')),
        ('PROCESSING', _('En cours')),
        ('SUCCESS', _('Réussi')),
        ('FAILED', _('Échoué')),
        ('CANCELLED', _('Annulé')),
    ]
    
    provider = models.CharField(_("Fournisseur"), max_length=30, choices=MobilePaymentConfig.PROVIDERS)
    transaction_id = models.CharField(_("ID Transaction"), max_length=100, unique=True, blank=True)
    phone_number = models.CharField(_("Numéro de téléphone"), max_length=20)
    amount = models.DecimalField(_("Montant"), max_digits=15, decimal_places=2)
    currency = models.CharField(_("Devise"), max_length=10, default="FCFA")
    status = models.CharField(_("Statut"), max_length=20, choices=STATUS_CHOICES, default='PENDING')
    reference = models.CharField(_("Référence"), max_length=100, blank=True, null=True)
    description = models.TextField(_("Description"), blank=True, null=True)
    response_data = models.JSONField(_("Données réponse"), blank=True, null=True)
    
    # Lien vers la vente
    sale = models.ForeignKey(
        'sales.Sale', on_delete=models.SET_NULL, null=True, blank=True,
        related_name='mobile_payments', verbose_name=_("Vente")
    )
    
    class Meta:
        verbose_name = _("Transaction paiement mobile")
        verbose_name_plural = _("Transactions paiement mobile")
    
    def __str__(self):
        return f"{self.get_provider_display()} - {self.amount} FCFA - {self.get_status_display()}"


class OrangeMoneyService:
    """Service d'intégration Orange Money."""
    
    @staticmethod
    def request_payment(phone_number, amount, reference, description=""):
        """Demander un paiement Orange Money."""
        import uuid
        import requests
        
        config = MobilePaymentConfig.objects.filter(
            provider='ORANGE_MONEY', is_active=True
        ).first()
        
        if not config:
            raise Exception("Orange Money non configuré")
        
        transaction_id = f"OM-{uuid.uuid4().hex[:10].upper()}"
        
        # Créer la transaction
        transaction = MobilePaymentTransaction.objects.create(
            provider='ORANGE_MONEY',
            transaction_id=transaction_id,
            phone_number=phone_number,
            amount=amount,
            reference=reference,
            description=description,
            status='PENDING'
        )
        
        # Simuler l'appel API Orange Money
        # En production, utiliser l'API réelle d'Orange
        try:
            # Simulation de succès pour la démo
            transaction.status = 'SUCCESS'
            transaction.response_data = {
                'status': 'SUCCESS',
                'message': 'Paiement effectué avec succès',
                'transaction_id': transaction_id,
                'amount': str(amount),
            }
            transaction.save()
            return {'success': True, 'transaction': transaction}
            
        except Exception as e:
            transaction.status = 'FAILED'
            transaction.response_data = {'error': str(e)}
            transaction.save()
            return {'success': False, 'error': str(e)}


class WaveService:
    """Service d'intégration Wave."""
    
    @staticmethod
    def request_payment(phone_number, amount, reference, description=""):
        """Demander un paiement Wave."""
        import uuid
        
        config = MobilePaymentConfig.objects.filter(
            provider='WAVE', is_active=True
        ).first()
        
        if not config:
            raise Exception("Wave non configuré")
        
        transaction_id = f"WV-{uuid.uuid4().hex[:10].upper()}"
        
        transaction = MobilePaymentTransaction.objects.create(
            provider='WAVE',
            transaction_id=transaction_id,
            phone_number=phone_number,
            amount=amount,
            reference=reference,
            description=description,
            status='PENDING'
        )
        
        # Simulation pour la démo
        transaction.status = 'SUCCESS'
        transaction.response_data = {
            'status': 'SUCCESS',
            'message': 'Paiement Wave effectué avec succès',
            'transaction_id': transaction_id,
        }
        transaction.save()
        
        return {'success': True, 'transaction': transaction}