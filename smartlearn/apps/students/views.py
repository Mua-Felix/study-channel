from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import StudentProfile
from apps.courses.models import Enrollment


@login_required
def student_dashboard(request):
    # Handled by administration/views.py — redirect there
    return redirect('dashboard:student')


@login_required
def student_list(request):
    if request.user.role not in ('admin', 'lecturer') and not request.user.is_staff:
        messages.error(request, "Access denied.")
        return redirect('/dashboard/')
    students = StudentProfile.objects.filter(
        is_active=True
    ).select_related('user').order_by('student_id')
    return render(request, 'students/list.html', {'students': students})


@login_required
def student_detail(request, student_id):
    if request.user.role not in ('admin', 'lecturer') and not request.user.is_staff:
        # Students can only view their own profile
        if request.user.role == 'student':
            try:
                own = request.user.student_profile
                if own.student_id != student_id:
                    messages.error(request, "Access denied.")
                    return redirect('/dashboard/')
            except StudentProfile.DoesNotExist:
                messages.error(request, "Access denied.")
                return redirect('/dashboard/')
    profile = get_object_or_404(StudentProfile, student_id=student_id)
    enrollments = Enrollment.objects.filter(
        student=profile
    ).select_related('course')
    return render(request, 'students/detail.html', {
        'profile': profile,
        'enrollments': enrollments,
    })
