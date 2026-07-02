from django.contrib import admin
from .models import Examination, ExamResult


@admin.register(Examination)
class ExaminationAdmin(admin.ModelAdmin):
    list_display = ['exam_code', 'title', 'course', 'exam_type', 'date', 'status']
    list_filter = ['exam_type', 'status', 'course']
    search_fields = ['exam_code', 'title', 'course__code']
    readonly_fields = ['exam_code']


@admin.register(ExamResult)
class ExamResultAdmin(admin.ModelAdmin):
    list_display = ['student', 'exam', 'marks_obtained', 'is_passed', 'graded_at']
    list_filter = ['is_passed', 'exam__course']
    search_fields = ['student__student_id', 'exam__title']
