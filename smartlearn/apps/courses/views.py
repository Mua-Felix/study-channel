from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Course, Enrollment
from apps.students.models import StudentProfile
from apps.lecturers.models import LecturerProfile


@login_required
def course_list(request):
    courses = Course.objects.filter(is_active=True).select_related('lecturer__user')
    enrolled_ids = []
    if request.user.role == 'student':
        try:
            profile = request.user.student_profile
            enrolled_ids = list(
                Enrollment.objects.filter(student=profile)
                .values_list('course_id', flat=True)
            )
        except StudentProfile.DoesNotExist:
            pass
    return render(request, 'courses/list.html', {
        'courses': courses,
        'enrolled_ids': enrolled_ids,
    })


@login_required
def course_detail(request, code):
    course = get_object_or_404(Course, code=code, is_active=True)
    is_enrolled = False
    if request.user.role == 'student':
        try:
            profile = request.user.student_profile
            is_enrolled = Enrollment.objects.filter(student=profile, course=course).exists()
        except StudentProfile.DoesNotExist:
            pass
    return render(request, 'courses/detail.html', {
        'course': course,
        'is_enrolled': is_enrolled,
    })


@login_required
def enroll_course(request, code):
    if request.user.role != 'student':
        messages.error(request, "Only students can enroll in courses.")
        return redirect('courses:list')
    course = get_object_or_404(Course, code=code, is_active=True)
    try:
        profile = request.user.student_profile
    except StudentProfile.DoesNotExist:
        profile = StudentProfile.objects.create(user=request.user)

    enrollment, created = Enrollment.objects.get_or_create(student=profile, course=course)
    if created:
        messages.success(request, f"Successfully enrolled in {course.title}!")
    else:
        messages.info(request, "You are already enrolled in this course.")
    return redirect('courses:detail', code=code)


@login_required
def my_courses(request):
    """Show enrolled courses for students, or assigned courses for lecturers."""
    if request.user.role == 'student':
        try:
            profile = request.user.student_profile
        except StudentProfile.DoesNotExist:
            profile = StudentProfile.objects.create(user=request.user)
        enrollments = Enrollment.objects.filter(
            student=profile, is_active=True
        ).select_related('course__lecturer__user')
        return render(request, 'courses/my_courses.html', {
            'enrollments': enrollments,
            'courses': [],
        })

    elif request.user.role == 'lecturer':
        try:
            profile = request.user.lecturer_profile
        except LecturerProfile.DoesNotExist:
            profile = LecturerProfile.objects.create(user=request.user)
        courses = Course.objects.filter(
            lecturer=profile, is_active=True
        ).prefetch_related('enrollments')
        return render(request, 'courses/my_courses.html', {
            'enrollments': [],
            'courses': courses,
        })

    return redirect('courses:list')
