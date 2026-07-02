from django.db import models
from apps.accounts.models import CustomUser
from core.constants import PAYMENT_STATUS, PAYMENT_METHODS
from core.utils.id_generator import generate_receipt_id


class FeeStructure(models.Model):
    name = models.CharField(max_length=200)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    currency = models.CharField(max_length=5, default='XAF')
    level = models.CharField(max_length=20, blank=True)
    department = models.CharField(max_length=100, blank=True)
    academic_year = models.CharField(max_length=10)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.name} - {self.amount:,.0f} FCFA"


class Payment(models.Model):
    receipt_id = models.CharField(max_length=20, unique=True, blank=True)
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='payments')
    fee = models.ForeignKey(FeeStructure, on_delete=models.SET_NULL, null=True, blank=True)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    currency = models.CharField(max_length=5, default='XAF')
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHODS)
    status = models.CharField(max_length=15, choices=PAYMENT_STATUS, default='pending')
    flutterwave_ref = models.CharField(max_length=200, blank=True)
    phone_number = models.CharField(max_length=20, blank=True, help_text="MTN/Orange MoMo number")
    description = models.CharField(max_length=300, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.receipt_id} - {self.user.get_full_name()} - {self.amount:,.0f} FCFA"

    def save(self, *args, **kwargs):
        if not self.receipt_id:
            self.receipt_id = generate_receipt_id()
        super().save(*args, **kwargs)

    def amount_formatted(self):
        return f"{self.amount:,.0f} FCFA"
