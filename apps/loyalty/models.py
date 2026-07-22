from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core.models import BaseModel
from apps.customers.models import Customer

class LoyaltyProgram(BaseModel):
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    points_per_fcfa = models.DecimalField(max_digits=10, decimal_places=2, default=0.01)
    minimum_points_redeem = models.IntegerField(default=100)
    fcfa_per_point_redeem = models.DecimalField(max_digits=10, decimal_places=2, default=1)
    is_active = models.BooleanField(default=True)
    def __str__(self): return self.name

class LoyaltyCard(BaseModel):
    customer = models.OneToOneField(Customer, on_delete=models.CASCADE, related_name='loyalty_card')
    card_number = models.CharField(max_length=50, unique=True, blank=True)
    program = models.ForeignKey(LoyaltyProgram, on_delete=models.PROTECT)
    points_balance = models.IntegerField(default=0)
    total_points_earned = models.IntegerField(default=0)
    total_points_redeemed = models.IntegerField(default=0)
    tier = models.CharField(max_length=20, choices=[('BRONZE','Bronze'),('SILVER','Argent'),('GOLD','Or'),('PLATINUM','Platine')], default='BRONZE')
    is_active = models.BooleanField(default=True)
    def save(self, *args, **kwargs):
        if not self.card_number:
            import uuid
            self.card_number = f'FID-{uuid.uuid4().hex[:8].upper()}'
        super().save(*args, **kwargs)

class LoyaltyTransaction(BaseModel):
    card = models.ForeignKey(LoyaltyCard, on_delete=models.CASCADE, related_name='transactions')
    transaction_type = models.CharField(max_length=10, choices=[('EARN','Gain'),('REDEEM','Echange'),('BONUS','Bonus'),('EXPIRY','Expiration')])
    points = models.IntegerField()
    amount = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    reference = models.CharField(max_length=100, blank=True)
    notes = models.TextField(blank=True)
