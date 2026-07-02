from django.contrib import admin
from .models import StudentProfile

@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ['student_id', 'get_full_name', 'department', 'level', 'gpa', 'is_active']
    list_filter = ['is_active', 'level', 'department', 'region']
    search_fields = ['student_id', 'user__first_name', 'user__last_name', 'user__email']

    def get_full_name(self, obj):
        return obj.user.get_full_name()
    get_full_name.short_description = 'Full Name'
