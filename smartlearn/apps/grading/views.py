from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import GradeReport
from apps.students.models import StudentProfile


@login_required
def my_grades(request):
    if request.user.role != 'student':
        messages.error(request, "This page is for students only.")
        return grade_overview(request)

    try:
        profile = request.user.student_profile
    except StudentProfile.DoesNotExist:
        profile = StudentProfile.objects.create(user=request.user)

    grades = GradeReport.objects.filter(
        student=profile
    ).select_related('course').order_by('-academic_year', 'course__code')
    return render(request, 'grading/my_grades.html', {'grades': grades})


@login_required
def grade_overview(request):
    if request.user.role == 'lecturer':
        try:
            grades = GradeReport.objects.filter(
                course__lecturer=request.user.lecturer_profile
            ).select_related('student__user', 'course').order_by('-created_at')
        except Exception:
            grades = GradeReport.objects.none()

    elif request.user.role == 'admin' or request.user.is_staff:
        grades = GradeReport.objects.all().select_related(
            'student__user', 'course'
        ).order_by('-created_at')

    else:
        return my_grades(request)

    return render(request, 'grading/overview.html', {'grades': grades})
