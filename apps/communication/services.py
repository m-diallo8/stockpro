"""
Services de communication : WhatsApp et SMS.
"""
import requests
from django.conf import settings
import logging

logger = logging.getLogger(__name__)


class WhatsAppService:
    """Service d'envoi de messages WhatsApp (via API WhatsApp Business)."""
    
    @staticmethod
    def send_invoice(phone_number, invoice):
        """Envoyer une facture via WhatsApp."""
        message = f"""
📄 *FACTURE {invoice.invoice_number}*
━━━━━━━━━━━━━━━━━
👤 *Client:* {invoice.customer.full_name}
📅 *Date:* {invoice.invoice_date.strftime('%d/%m/%Y')}
💰 *Total:* {invoice.total_amount:,.0f} FCFA
📆 *Échéance:* {invoice.due_date.strftime('%d/%m/%Y')}
━━━━━━━━━━━━━━━━━
Merci de votre confiance ! 🙏
        """.strip()
        
        return WhatsAppService._send_message(phone_number, message)
    
    @staticmethod
    def send_payment_confirmation(phone_number, sale, payment):
        """Envoyer une confirmation de paiement."""
        message = f"""
✅ *PAIEMENT CONFIRMÉ*
━━━━━━━━━━━━━━━━━
🧾 *Vente:* {sale.sale_number}
💰 *Montant:* {payment.amount:,.0f} FCFA
💳 *Mode:* {payment.get_payment_method_display()}
📅 *Date:* {payment.payment_date.strftime('%d/%m/%Y %H:%M')}
━━━━━━━━━━━━━━━━━
Merci ! 🙏
        """.strip()
        
        return WhatsAppService._send_message(phone_number, message)
    
    @staticmethod
    def _send_message(phone, message):
        """Envoyer un message WhatsApp via l'API."""
        # Simulation pour la démo
        logger.info(f"WhatsApp envoyé à {phone}: {message[:50]}...")
        return {'success': True, 'message': 'Message envoyé (simulation)'}


class SMSService:
    """Service d'envoi de SMS."""
    
    @staticmethod
    def send_alert(phone, message):
        """Envoyer une alerte SMS."""
        logger.info(f"SMS envoyé à {phone}: {message[:50]}...")
        return {'success': True, 'message': 'SMS envoyé (simulation)'}
    
    @staticmethod
    def send_low_stock_alert(phone, product_name, current_stock):
        """Alerte stock faible."""
        message = f"⚠️ STOCKPRO: {product_name} - Stock faible: {current_stock} restant(s). Veuillez réapprovisionner."
        return SMSService.send_alert(phone, message)
    
    @staticmethod
    def send_payment_reminder(phone, customer_name, amount, due_date):
        """Rappel de paiement."""
        message = f"STOCKPRO: Bonjour {customer_name}, rappel paiement {amount:,.0f} FCFA, échéance {due_date}. Merci."
        return SMSService.send_alert(phone, message)