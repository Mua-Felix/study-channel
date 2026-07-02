from django.contrib import admin
from .models import GradeReport


@admin.register(GradeReport)
class GradeReportAdmin(admin.ModelAdmin):
    list_display = ['student', 'course', 'academic_year', 'semester', 'total_score', 'grade']
    list_filter = ['grade', 'academic_year', 'semester']
    search_fields = ['student__student_id', 'student__user__first_name', 'course__code']
    readonly_fields = ['total_score', 'grade']
