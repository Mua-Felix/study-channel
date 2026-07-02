from django.contrib import admin
from .models import Assignment, Submission


@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):
    list_display = ['title', 'course', 'due_date', 'total_marks', 'is_active']
    list_filter = ['is_active', 'course']
    search_fields = ['title', 'course__code']


@admin.register(Submission)
class SubmissionAdmin(admin.ModelAdmin):
    list_display = ['student', 'assignment', 'status', 'marks_obtained', 'submitted_at']
    list_filter = ['status', 'assignment__course']
    search_fields = ['student__student_id', 'assignment__title']
