from django.db import models
from users.models import User


class DiscountCode(models.Model):
    code = models.CharField(max_length=25, unique=True)
    discount_amount = models.IntegerField(null=False, blank=False)


class Transaction(models.Model):
    authority = models.CharField(max_length=50, unique=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=False)
    discount = models.ForeignKey(
        DiscountCode, on_delete=models.CASCADE, null=False, blank=True
    )
    amount = models.IntegerField(null=False, blank=False)
    ref_id = models.IntegerField(null=True)
    card_pan = models.CharField(max_length=16, null=True)
    card_hash = models.CharField(max_length=100, null=True)
    fee = models.IntegerField(null=True)
    status = models.CharField(max_length=15, default="unknown")
    created_at = models.DateTimeField(auto_now_add=True)
