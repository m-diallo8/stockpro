"""
Service d'envoi d'emails automatiques pour STOCKPRO.
"""
from django.core.mail import send_mail, EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.conf import settings
from threading import Thread
import logging

logger = logging.getLogger(__name__)


class EmailService:
    """Service d'envoi d'emails transactionnels."""
    
    @staticmethod
    def send_async(subject, html_content, recipient_list, attachments=None):
        """Envoyer un email en arrière-plan (thread)."""
        thread = Thread(
            target=EmailService._send,
            args=(subject, html_content, recipient_list, attachments)
        )
        thread.start()
    
    @staticmethod
    def _send(subject, html_content, recipient_list, attachments=None):
        """Envoyer l'email."""
        try:
            plain_message = strip_tags(html_content)
            
            msg = EmailMultiAlternatives(
                subject=subject,
                body=plain_message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                to=recipient_list,
            )
            msg.attach_alternative(html_content, "text/html")
            
            if attachments:
                for attachment in attachments:
                    msg.attach_file(attachment)
            
            msg.send()
            logger.info(f"Email envoyé: {subject} à {recipient_list}")
        except Exception as e:
            logger.error(f"Erreur envoi email: {e}")
    
    @staticmethod
    def send_invoice(invoice, recipient_email):
        """Envoyer une facture par email."""
        subject = f"Facture {invoice.invoice_number} - STOCKPRO"
        
        context = {
            'invoice': invoice,
            'items': invoice.items.all(),
            'company': settings.COMPANY_NAME if hasattr(settings, 'COMPANY_NAME') else 'STOCKPRO',
        }
        
        html_content = render_to_string('emails/invoice_email.html', context)
        
        # Générer PDF en pièce jointe
        from apps.invoices.views import generate_invoice_pdf
        pdf_path = generate_invoice_pdf(invoice, save_to_file=True)
        
        EmailService.send_async(
            subject=subject,
            html_content=html_content,
            recipient_list=[recipient_email],
            attachments=[pdf_path] if pdf_path else None
        )
    
    @staticmethod
    def send_payment_confirmation(payment):
        """Envoyer une confirmation de paiement."""
        sale = payment.sale
        customer = sale.customer
        
        if not customer or not customer.email:
            return
        
        subject = f"Confirmation de paiement - {sale.sale_number}"
        
        context = {
            'customer': customer,
            'sale': sale,
            'payment': payment,
        }
        
        html_content = render_to_string('emails/payment_confirmation.html', context)
        
        EmailService.send_async(
            subject=subject,
            html_content=html_content,
            recipient_list=[customer.email]
        )
    
    @staticmethod
    def send_invoice_reminder(invoice):
        """Envoyer une relance de facture impayée."""
        customer = invoice.customer
        
        if not customer or not customer.email:
            return
        
        subject = f"Relance - Facture {invoice.invoice_number} - STOCKPRO"
        
        context = {
            'customer': customer,
            'invoice': invoice,
            'days_overdue': (invoice.due_date - invoice.invoice_date).days if invoice.due_date else 0,
        }
        
        html_content = render_to_string('emails/invoice_reminder.html', context)
        
        EmailService.send_async(
            subject=subject,
            html_content=html_content,
            recipient_list=[customer.email]
        )
    
    @staticmethod
    def send_welcome_email(user):
        """Envoyer un email de bienvenue."""
        if not user.email:
            return
        
        subject = f"Bienvenue sur STOCKPRO, {user.get_full_name() or user.username} !"
        
        context = {
            'user': user,
        }
        
        html_content = render_to_string('emails/welcome_email.html', context)
        
        EmailService.send_async(
            subject=subject,
            html_content=html_content,
            recipient_list=[user.email]
        )
    
    @staticmethod
    def send_low_stock_alert(products, recipients):
        """Envoyer une alerte de stock faible."""
        if not recipients:
            return
        
        subject = f"⚠️ Alerte Stock - {len(products)} produit(s) en stock faible"
        
        context = {
            'products': products,
        }
        
        html_content = render_to_string('emails/low_stock_alert.html', context)
        
        EmailService.send_async(
            subject=subject,
            html_content=html_content,
            recipient_list=recipients
        )


def generate_invoice_pdf(invoice, save_to_file=False):
    """Générer le PDF d'une facture."""
    from xhtml2pdf import pisa
    from io import BytesIO
    import os
    from django.conf import settings
    
    template = render_to_string('invoices/invoice_pdf.html', {
        'invoice': invoice,
        'items': invoice.items.all(),
    })
    
    result = BytesIO()
    pdf = pisa.CreatePDF(BytesIO(template.encode('UTF-8')), result)
    
    if pdf.err:
        return None
    
    if save_to_file:
        pdf_dir = os.path.join(settings.MEDIA_ROOT, 'invoices', 'pdf')
        os.makedirs(pdf_dir, exist_ok=True)
        pdf_path = os.path.join(pdf_dir, f'{invoice.invoice_number}.pdf')
        with open(pdf_path, 'wb') as f:
            f.write(result.getvalue())
        return pdf_path
    
    return result.getvalue()