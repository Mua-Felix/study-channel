from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Avg
from django.utils import timezone

from .models import ParentProfile, ParentChildLink, FamilyMessage
from apps.students.models import StudentProfile
from apps.courses.models import Enrollment
from apps.assignments.models import Submission, Assignment
from apps.attendance.models import AttendanceRecord
from apps.examinations.models import ExamResult
from apps.grading.models import GradeReport
from apps.lms.models import QuizAttempt, StudentProgress
from core.utils.helpers import get_greeting, get_academic_year


def _get_or_create_parent(request):
    """Get or create parent profile safely."""
    try:
        return request.user.parent_profile
    except ParentProfile.DoesNotExist:
        return ParentProfile.objects.create(user=request.user)


def _build_child_snapshot(link):
    """Build a complete data snapshot for one child — handles empty data gracefully."""
    child = link.child
    now = timezone.now()

    # Courses the child is enrolled in
    enrollments = Enrollment.objects.filter(
        student=child, is_active=True
    ).select_related('course__lecturer__user')

    enrolled_course_ids = list(enrollments.values_list('course_id', flat=True))

    # Attendance
    attendance_rate = AttendanceRecord.get_student_rate(child)

    # Assignments
    all_assignments = Assignment.objects.filter(
        course__in=enrolled_course_ids, is_active=True
    )
    submitted_ids = list(
        Submission.objects.filter(student=child).values_list('assignment_id', flat=True)
    )
    pending_assignments = all_assignments.exclude(id__in=submitted_ids).filter(due_date__gte=now)
    overdue_assignments = all_assignments.exclude(id__in=submitted_ids).filter(due_date__lt=now)

    # Grades
    grade_reports = GradeReport.objects.filter(
        student=child
    ).select_related('course').order_by('-academic_year', 'course__code')
    avg_result = grade_reports.aggregate(avg=Avg('total_score'))
    avg_score = round(avg_result['avg'] or 0, 1)

    # Quiz performance
    quiz_attempts = QuizAttempt.objects.filter(student=child).order_by('-started_at')
    quiz_count = quiz_attempts.count()
    quiz_pass_rate = 0
    if quiz_count:
        passed = quiz_attempts.filter(is_passed=True).count()
        quiz_pass_rate = round(passed / quiz_count * 100)

    # Exam results
    exam_results = ExamResult.objects.filter(
        student=child
    ).select_related('exam__course').order_by('-graded_at')[:5]

    # Learning material progress
    total_mat = StudentProgress.objects.filter(student=child)
    completed_mat = total_mat.filter(completed=True).count()
    total_mat_count = total_mat.count()
    progress_pct = round(completed_mat / total_mat_count * 100) if total_mat_count else 0

    # Overall academic status
    if attendance_rate >= 80 and avg_score >= 14:
        status, status_label, status_color = 'excellent', 'Excellent', 'success'
    elif attendance_rate < 60 or avg_score < 10:
        status, status_label, status_color = 'needs_attention', 'Needs Attention', 'danger'
    elif attendance_rate >= 60 and avg_score >= 10:
        status, status_label, status_color = 'good', 'Good Standing', 'primary'
    else:
        status, status_label, status_color = 'average', 'Average', 'warning'

    return {
        'link': link,
        'child': child,
        'enrollments': enrollments,
        'enrollment_count': enrollments.count(),
        'attendance_rate': attendance_rate,
        'pending_assignments': pending_assignments,
        'overdue_assignments': overdue_assignments,
        'pending_count': pending_assignments.count(),
        'overdue_count': overdue_assignments.count(),
        'grade_reports': grade_reports,
        'avg_score': avg_score,
        'quiz_pass_rate': quiz_pass_rate,
        'quiz_attempts': quiz_attempts[:3],
        'exam_results': exam_results,
        'completed_materials': completed_mat,
        'progress_pct': progress_pct,
        'status': status,
        'status_label': status_label,
        'status_color': status_color,
    }


@login_required
def family_dashboard(request):
    """Main family dashboard — all children in one view."""
    if request.user.role != 'parent':
        messages.error(request, "Access denied. Parent accounts only.")
        return redirect('/dashboard/')

    profile = _get_or_create_parent(request)
    links = ParentChildLink.objects.filter(
        parent=profile, is_approved=True
    ).select_related('child__user')

    children_data = [_build_child_snapshot(link) for link in links]

    total_children = len(children_data)
    children_needing_attention = [c for c in children_data if c['status'] == 'needs_attention']
    total_overdue = sum(c['overdue_count'] for c in children_data)
    family_avg_score = (
        round(sum(c['avg_score'] for c in children_data) / total_children, 1)
        if total_children else 0
    )
    family_avg_attendance = (
        round(sum(c['attendance_rate'] for c in children_data) / total_children, 1)
        if total_children else 0
    )
    unread_messages = FamilyMessage.objects.filter(
        parent=profile, direction='to_parent', is_read=False
    ).count()

    return render(request, 'parents/family_dashboard.html', {
        'greeting': get_greeting(request.user),
        'academic_year': get_academic_year(),
        'profile': profile,
        'children_data': children_data,
        'total_children': total_children,
        'children_needing_attention': children_needing_attention,
        'total_overdue': total_overdue,
        'family_avg_score': family_avg_score,
        'family_avg_attendance': family_avg_attendance,
        'unread_messages': unread_messages,
    })


@login_required
def child_detail(request, student_id):
    """Deep-dive per-child academic report (6 tabs)."""
    if request.user.role != 'parent':
        messages.error(request, "Access denied.")
        return redirect('/dashboard/')

    profile = _get_or_create_parent(request)
    link = get_object_or_404(
        ParentChildLink,
        parent=profile,
        child__student_id=student_id,
        is_approved=True
    )
    snapshot = _build_child_snapshot(link)

    # Full (unsliced) data for the detail tabs
    all_grades = GradeReport.objects.filter(
        student=link.child
    ).select_related('course').order_by('-academic_year', 'course__code')

    all_quizzes = QuizAttempt.objects.filter(
        student=link.child
    ).select_related('quiz__course').order_by('-started_at')

    all_exams = ExamResult.objects.filter(
        student=link.child
    ).select_related('exam__course').order_by('-graded_at')

    # Attendance breakdown per enrolled course
    attendance_by_course = []
    for enrollment in snapshot['enrollments']:
        course = enrollment.course
        total = AttendanceRecord.objects.filter(
            student=link.child, session__course=course
        ).count()
        present = AttendanceRecord.objects.filter(
            student=link.child,
            session__course=course,
            status__in=['present', 'late']
        ).count()
        rate = round(present / total * 100) if total else 0
        attendance_by_course.append({
            'course': course,
            'total': total,
            'present': present,
            'rate': rate,
        })

    return render(request, 'parents/child_detail.html', {
        **snapshot,
        'all_grades': all_grades,
        'all_quizzes': all_quizzes,
        'all_exams': all_exams,
        'attendance_by_course': attendance_by_course,
        'academic_year': get_academic_year(),
    })


@login_required
def add_child_request(request):
    """Link a child to this parent account using student ID."""
    if request.user.role != 'parent':
        return redirect('/dashboard/')

    profile = _get_or_create_parent(request)

    if request.method == 'POST':
        student_id = request.POST.get('student_id', '').strip().upper()
        relationship = request.POST.get('relationship', 'guardian')

        if not student_id:
            messages.error(request, "Please enter a student ID.")
            return redirect('parents:family_dashboard')

        try:
            child = StudentProfile.objects.get(student_id=student_id, is_active=True)
            link, created = ParentChildLink.objects.get_or_create(
                parent=profile,
                child=child,
                defaults={'relationship': relationship, 'is_approved': True}
            )
            if created:
                messages.success(
                    request,
                    f"✅ {child.user.get_full_name()} ({student_id}) "
                    f"added to your family account!"
                )
            else:
                messages.info(
                    request,
                    f"{child.user.get_full_name()} is already linked to your account."
                )
        except StudentProfile.DoesNotExist:
            messages.error(
                request,
                f"No active student found with ID '{student_id}'. "
                f"Please verify the ID and try again."
            )
        return redirect('parents:family_dashboard')

    return render(request, 'parents/add_child.html', {
        'profile': profile,
        'relationship_choices': ParentChildLink.RELATIONSHIP_CHOICES,
    })


@login_required
def remove_child(request, student_id):
    """Remove a child link from this family account."""
    if request.user.role != 'parent':
        return redirect('/dashboard/')

    profile = _get_or_create_parent(request)
    link = get_object_or_404(
        ParentChildLink,
        parent=profile,
        child__student_id=student_id
    )
    child_name = link.child.user.get_full_name()
    link.delete()
    messages.success(request, f"{child_name} has been removed from your family account.")
    return redirect('parents:family_dashboard')


@login_required
def family_messages(request):
    """View all institution messages for this family."""
    if request.user.role != 'parent':
        return redirect('/dashboard/')

    profile = _get_or_create_parent(request)
    # Mark all incoming messages as read
    FamilyMessage.objects.filter(
        parent=profile, direction='to_parent', is_read=False
    ).update(is_read=True)

    all_messages = FamilyMessage.objects.filter(
        parent=profile
    ).select_related('regarding_child__user').order_by('-created_at')

    return render(request, 'parents/messages.html', {
        'profile': profile,
        'messages_list': all_messages,
    })


@login_required
def parent_dashboard(request):
    """Legacy redirect to family dashboard."""
    return redirect('parents:family_dashboard')
