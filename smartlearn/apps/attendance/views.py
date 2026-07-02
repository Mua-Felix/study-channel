from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .models import AttendanceSession, AttendanceRecord
from apps.courses.models import Course, Enrollment


@login_required
def take_attendance(request, course_code):
    if request.user.role not in ('lecturer', 'admin') and not request.user.is_staff:
        messages.error(request, "Access denied.")
        return redirect('/dashboard/')

    course = get_object_or_404(Course, code=course_code, is_active=True)
    today = timezone.now().date()

    session, created = AttendanceSession.objects.get_or_create(
        course=course,
        date=today,
        defaults={'created_by': request.user}
    )

    enrollments = Enrollment.objects.filter(
        course=course, is_active=True
    ).select_related('student__user')

    if request.method == 'POST':
        for enrollment in enrollments:
            status = request.POST.get(f'status_{enrollment.student.id}', 'absent')
            AttendanceRecord.objects.update_or_create(
                session=session,
                student=enrollment.student,
                defaults={'status': status}
            )
        messages.success(
            request,
            f"Attendance saved for {course.code} on {today.strftime('%d %B %Y')}."
        )
        return redirect('courses:detail', code=course_code)

    # Build existing records dict for pre-filling form
    existing = {
        r.student_id: r
        for r in AttendanceRecord.objects.filter(session=session)
    }

    return render(request, 'attendance/take.html', {
        'course': course,
        'session': session,
        'enrollments': enrollments,
        'records': existing,
    })


@login_required
def attendance_report(request, course_code):
    course = get_object_or_404(Course, code=course_code, is_active=True)
    sessions = AttendanceSession.objects.filter(
        course=course
    ).order_by('-date').prefetch_related('records')
    return render(request, 'attendance/report.html', {
        'course': course,
        'sessions': sessions,
    })
