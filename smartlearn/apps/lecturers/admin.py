from django.contrib import admin
from .models import LecturerProfile

@admin.register(LecturerProfile)
class LecturerProfileAdmin(admin.ModelAdmin):
    list_display = ['lecturer_id', 'get_full_name', 'department', 'specialization', 'is_active']
    list_filter = ['is_active', 'department']
    search_fields = ['lecturer_id', 'user__first_name', 'user__last_name']

    def get_full_name(self, obj):
        return obj.user.get_full_name()
    get_full_name.short_description = 'Full Name'
