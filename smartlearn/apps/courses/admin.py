from django.contrib import admin
from .models import Course, Enrollment

@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ['code', 'title', 'lecturer', 'credits', 'department', 'level', 'is_active']
    list_filter = ['is_active', 'department', 'level']
    search_fields = ['code', 'title']

@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ['student', 'course', 'enrolled_at', 'grade', 'score', 'is_active']
    list_filter = ['is_active', 'course']
    search_fields = ['student__student_id', 'student__user__first_name']
