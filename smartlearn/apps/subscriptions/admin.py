from django.contrib import admin
from .models import SubscriptionPlan, UserSubscription


@admin.register(SubscriptionPlan)
class SubscriptionPlanAdmin(admin.ModelAdmin):
    list_display = ['display_name', 'price_monthly', 'price_yearly', 'max_courses', 'ai_access', 'is_active']
    list_filter = ['is_active', 'ai_access']


@admin.register(UserSubscription)
class UserSubscriptionAdmin(admin.ModelAdmin):
    list_display = ['user', 'plan', 'billing_cycle', 'status', 'started_at', 'expires_at']
    list_filter = ['status', 'billing_cycle']
    search_fields = ['user__username', 'user__email']
