from django.contrib import admin
from .models import SystemSetting, AuditLog


@admin.register(SystemSetting)
class SystemSettingAdmin(admin.ModelAdmin):
    list_display = ['key', 'value', 'description', 'updated_at']
    search_fields = ['key', 'value']


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ['user', 'action', 'model_name', 'description', 'ip_address', 'created_at']
    list_filter = ['action', 'model_name']
    search_fields = ['user__username', 'description']
    readonly_fields = ['user', 'action', 'model_name', 'object_id', 'description', 'ip_address', 'created_at']

    def has_add_permission(self, request):
        return False  # Logs are created programmatically only

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser
