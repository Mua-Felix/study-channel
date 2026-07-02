from django.contrib import admin
from .models import AttendanceSession, AttendanceRecord


@admin.register(AttendanceSession)
class AttendanceSessionAdmin(admin.ModelAdmin):
    list_display = ['course', 'date', 'topic', 'created_by', 'created_at']
    list_filter = ['course', 'date']
    search_fields = ['course__code', 'topic']


@admin.register(AttendanceRecord)
class AttendanceRecordAdmin(admin.ModelAdmin):
    list_display = ['student', 'session', 'status', 'remarks']
    list_filter = ['status', 'session__course']
    search_fields = ['student__student_id', 'student__user__first_name']
