from django.db import models
from apps.accounts.models import CustomUser
from core.constants import SUBSCRIPTION_PLANS


class SubscriptionPlan(models.Model):
    name = models.CharField(max_length=50, choices=SUBSCRIPTION_PLANS, unique=True)
    display_name = models.CharField(max_length=100)
    price_monthly = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    price_yearly = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    currency = models.CharField(max_length=5, default='XAF')
    max_courses = models.IntegerField(default=-1, help_text="-1 for unlimited")
    ai_access = models.BooleanField(default=False)
    features = models.JSONField(default=list)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.display_name} - {self.price_monthly:,.0f} FCFA/mo"


class UserSubscription(models.Model):
    BILLING_CHOICES = [('monthly', 'Monthly'), ('yearly', 'Yearly')]
    STATUS_CHOICES = [('active', 'Active'), ('expired', 'Expired'), ('cancelled', 'Cancelled')]

    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name='subscription')
    plan = models.ForeignKey(SubscriptionPlan, on_delete=models.PROTECT)
    billing_cycle = models.CharField(max_length=10, choices=BILLING_CHOICES, default='monthly')
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='active')
    started_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    auto_renew = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.user.username} - {self.plan.display_name}"

    def is_active_sub(self):
        from django.utils import timezone
        if self.status != 'active':
            return False
        if self.expires_at and self.expires_at < timezone.now():
            return False
        return True
