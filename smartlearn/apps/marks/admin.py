from django.contrib import admin
from .models import MarkEntry, MarkUploadBatch


@admin.register(MarkEntry)
class MarkEntryAdmin(admin.ModelAdmin):
    list_display = ['student', 'course', 'mark_type', 'score', 'grade_letter', 'academic_year', 'semester', 'entered_by']
    list_filter = ['mark_type', 'academic_year', 'semester', 'course']
    search_fields = ['student__student_id', 'student__user__first_name', 'course__code']
    readonly_fields = ['grade_letter', 'is_pass', 'created_at', 'updated_at']


@admin.register(MarkUploadBatch)
class MarkUploadBatchAdmin(admin.ModelAdmin):
    list_display = ['uploaded_by', 'course', 'mark_type', 'status', 'records_total',
                    'records_success', 'records_failed', 'created_at']
    list_filter = ['status', 'mark_type', 'course']
    readonly_fields = ['records_total', 'records_success', 'records_failed',
                       'errors_log', 'status', 'created_at']
