from django.contrib import admin
from .models import PlatformStat, AIUsageLog


@admin.register(PlatformStat)
class PlatformStatAdmin(admin.ModelAdmin):
    list_display = ['date', 'total_users', 'total_students', 'total_courses', 'payments_today']
    readonly_fields = ['date']


@admin.register(AIUsageLog)
class AIUsageLogAdmin(admin.ModelAdmin):
    list_display = ['user', 'feature', 'tokens_used', 'created_at']
    list_filter = ['feature']
    readonly_fields = ['created_at']
