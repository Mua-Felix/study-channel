from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum
from apps.accounts.models import CustomUser
from apps.students.models import StudentProfile
from apps.lecturers.models import LecturerProfile
from apps.courses.models import Course, Enrollment
from apps.finance.models import Payment
from apps.assignments.models import Assignment
from apps.examinations.models import Examination
from core.utils.helpers import get_greeting, get_academic_year


@login_required
def dashboard_router(request):
    user = request.user
    if user.is_admin or user.is_staff:
        return redirect('dashboard:admin')
    elif user.role == 'student':
        return redirect('dashboard:student')
    elif user.role == 'lecturer':
        return redirect('dashboard:lecturer')
    elif user.role == 'parent':
        return redirect('dashboard:parent')
    return redirect('dashboard:admin')


@login_required
def admin_dashboard(request):
    if not (request.user.is_admin or request.user.is_staff):
        messages.error(request, "Access denied.")
        return redirect('dashboard:student')

    context = {
        'greeting': get_greeting(request.user),
        'academic_year': get_academic_year(),
        'total_students': StudentProfile.objects.count(),
        'total_lecturers': LecturerProfile.objects.count(),
        'total_courses': Course.objects.filter(is_active=True).count(),
        'total_enrollments': Enrollment.objects.count(),
        'recent_payments': Payment.objects.filter(status='completed').order_by('-created_at')[:5],
        'recent_students': StudentProfile.objects.order_by('-enrollment_date')[:5],
        'revenue': Payment.objects.filter(status='completed').aggregate(t=Sum('amount'))['t'] or 0,
        'pending_payments': Payment.objects.filter(status='pending').count(),
    }
    return render(request, 'administration/admin_dashboard.html', context)


@login_required
def student_dashboard(request):
    if request.user.role != 'student':
        return redirect('dashboard:router')
    try:
        profile = request.user.student_profile
    except StudentProfile.DoesNotExist:
        profile = StudentProfile.objects.create(user=request.user)

    from apps.attendance.models import AttendanceRecord
    from apps.assignments.models import Submission
    enrollments = Enrollment.objects.filter(student=profile, is_active=True).select_related('course')
    upcoming_exams = Examination.objects.filter(
        course__in=enrollments.values_list('course', flat=True),
        status='scheduled'
    ).order_by('date')[:3]
    pending_assignments = Assignment.objects.filter(
        course__in=enrollments.values_list('course', flat=True),
        is_active=True
    ).exclude(
        submissions__student=profile
    ).order_by('due_date')[:5]

    context = {
        'greeting': get_greeting(request.user),
        'profile': profile,
        'enrollments': enrollments,
        'total_courses': enrollments.count(),
        'upcoming_exams': upcoming_exams,
        'pending_assignments': pending_assignments,
        'attendance_rate': AttendanceRecord.get_student_rate(profile),
        'completed_assignments': Submission.objects.filter(student=profile).count(),
    }
    return render(request, 'students/dashboard.html', context)


@login_required
def lecturer_dashboard(request):
    if request.user.role != 'lecturer':
        return redirect('dashboard:router')
    try:
        profile = request.user.lecturer_profile
    except LecturerProfile.DoesNotExist:
        profile = LecturerProfile.objects.create(user=request.user)

    courses = Course.objects.filter(lecturer=profile, is_active=True)
    total_students = Enrollment.objects.filter(course__in=courses, is_active=True).values('student').distinct().count()
    pending_submissions = 0
    from apps.assignments.models import Submission
    for c in courses:
        pending_submissions += Submission.objects.filter(
            assignment__course=c, status='submitted'
        ).count()

    context = {
        'greeting': get_greeting(request.user),
        'profile': profile,
        'courses': courses,
        'total_students': total_students,
        'pending_submissions': pending_submissions,
        'recent_exams': Examination.objects.filter(course__in=courses).order_by('-date')[:5],
    }
    return render(request, 'lecturers/dashboard.html', context)


@login_required
def parent_dashboard(request):
    """Routes to the enhanced family dashboard."""
    if request.user.role != 'parent':
        return redirect('dashboard:router')
    return redirect('parents:family_dashboard')
