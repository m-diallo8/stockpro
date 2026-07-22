"""
Signal handlers for automatic notifications.
"""
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.conf import settings
from django.contrib.auth import get_user_model
from django.utils import timezone

from .models import Notification
from apps.inventory.models import StockMovement, StockItem
from apps.sales.models import Sale, SalePayment
from apps.purchases.models import PurchaseOrder, PurchasePayment
from apps.invoices.models import Invoice

User = get_user_model()


def get_notifiable_users(roles):
    """Helper pour obtenir les utilisateurs par rôles."""
    return User.objects.filter(role__in=roles, is_active=True)


@receiver(post_save, sender=StockMovement)
def notify_stock_movement(sender, instance, created, **kwargs):
    """Notify on stock movements."""
    if not created:
        return
    
    stock_item = StockItem.objects.filter(
        product=instance.product,
        warehouse=instance.warehouse
    ).first()
    
    if stock_item:
        users = get_notifiable_users(['ADMIN', 'MANAGER', 'STOREKEEPER'])
        
        if stock_item.is_out_of_stock:
            for user in users:
                Notification.create_notification(
                    user=user,
                    title='Rupture de stock !',
                    message=f'{instance.product.name} est en rupture de stock dans {instance.warehouse.name}.',
                    notification_type='DANGER',
                    category='STOCK',
                    link=f'/products/{instance.product.pk}/'
                )
        elif stock_item.is_low_stock:
            for user in users:
                Notification.create_notification(
                    user=user,
                    title='Stock faible',
                    message=f'{instance.product.name} : {stock_item.quantity} restant(s) dans {instance.warehouse.name}.',
                    notification_type='WARNING',
                    category='STOCK',
                    link=f'/products/{instance.product.pk}/'
                )


@receiver(post_save, sender=Sale)
def notify_sale(sender, instance, created, **kwargs):
    """Notify on new sales."""
    if not created:
        return
    
    users = get_notifiable_users(['ADMIN', 'MANAGER', 'ACCOUNTANT'])
    for user in users:
        Notification.create_notification(
            user=user,
            title='Nouvelle vente',
            message=f'Vente {instance.sale_number} créée : {instance.total_amount} FCFA.',
            notification_type='INFO',
            category='SALE',
            link=f'/sales/{instance.pk}/'
        )


@receiver(post_save, sender=SalePayment)
def notify_sale_payment(sender, instance, created, **kwargs):
    """Notify on payments received."""
    if not created:
        return
    
    users = get_notifiable_users(['ADMIN', 'MANAGER', 'ACCOUNTANT'])
    for user in users:
        Notification.create_notification(
            user=user,
            title='Paiement reçu',
            message=f'Paiement de {instance.amount} FCFA pour la vente {instance.sale.sale_number}.',
            notification_type='SUCCESS',
            category='PAYMENT',
            link=f'/sales/{instance.sale.pk}/'
        )


@receiver(post_save, sender=Invoice)
def notify_invoice(sender, instance, created, **kwargs):
    """Notify on invoice status changes."""
    if instance.status == 'OVERDUE':
        users = get_notifiable_users(['ADMIN', 'MANAGER', 'ACCOUNTANT'])
        for user in users:
            Notification.create_notification(
                user=user,
                title='Facture en retard',
                message=f'La facture {instance.invoice_number} ({instance.customer.full_name}) est en retard de paiement.',
                notification_type='DANGER',
                category='INVOICE',
                link=f'/invoices/{instance.pk}/'
            )


@receiver(post_save, sender=PurchaseOrder)
def notify_purchase(sender, instance, created, **kwargs):
    """Notify on purchase order status changes."""
    if instance.status == 'RECEIVED':
        users = get_notifiable_users(['ADMIN', 'MANAGER', 'STOREKEEPER'])
        for user in users:
            Notification.create_notification(
                user=user,
                title='Commande reçue',
                message=f'Commande {instance.order_number} reçue de {instance.supplier.company_name}.',
                notification_type='SUCCESS',
                category='PURCHASE',
                link=f'/purchases/{instance.pk}/'
            )