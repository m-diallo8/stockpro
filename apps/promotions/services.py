"""
Service de gestion des promotions.
"""
from django.utils import timezone
from .models import Promotion, Coupon
from django.db import models

class PromotionService:
    """Service pour appliquer les promotions."""
    
    @staticmethod
    def get_active_promotions(product=None, category=None):
        """Récupérer les promotions actives."""
        now = timezone.now()
        promotions = Promotion.objects.filter(
            is_active=True,
            start_date__lte=now,
            end_date__gte=now
        )
        
        if product:
            promotions = promotions.filter(
                models.Q(applies_to='ALL') |
                models.Q(applies_to='PRODUCTS', products=product) |
                models.Q(applies_to='CATEGORIES', categories=product.category)
            )
        
        return promotions
    
    @staticmethod
    def get_best_discount(amount, product=None, quantity=1, promo_code=None):
        """Obtenir la meilleure remise disponible."""
        promotions = PromotionService.get_active_promotions(product)
        
        if promo_code:
            promotions = promotions.filter(promo_code=promo_code)
        
        best_discount = 0
        best_promotion = None
        
        for promo in promotions:
            discount = promo.apply_discount(amount, product, quantity)
            if discount > best_discount:
                best_discount = discount
                best_promotion = promo
        
        return best_discount, best_promotion
    
    @staticmethod
    def validate_promo_code(code, amount, product=None):
        """Valider un code promo."""
        try:
            promo = Promotion.objects.get(promo_code=code, is_active=True)
            
            if not promo.is_valid:
                return {'valid': False, 'message': 'Code promo expiré'}
            
            if promo.remaining_uses is not None and promo.remaining_uses <= 0:
                return {'valid': False, 'message': 'Code promo épuisé'}
            
            discount = promo.apply_discount(amount, product)
            
            return {
                'valid': True,
                'discount': discount,
                'promotion_name': promo.name,
                'discount_type': promo.discount_type,
                'discount_value': promo.discount_value,
            }
        except Promotion.DoesNotExist:
            return {'valid': False, 'message': 'Code promo invalide'}