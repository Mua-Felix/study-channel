from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse, JsonResponse
from django.db.models import Avg, Count
from django.utils import timezone

from .models import MarkEntry, MarkUploadBatch
from .services import process_marks_excel, generate_marks_template
from apps.courses.models import Course
from apps.students.models import StudentProfile
from core.utils.helpers import get_academic_year


MARK_TYPES = [
    ('ca', 'CA (Continuous Assessment)'),
    ('ca1', 'CA 1'), ('ca2', 'CA 2'), ('ca3', 'CA 3'),
    ('midterm', 'Mid-Term Exam'),
    ('final', 'Final Exam'),
    ('practical', 'Practical/Lab'),
    ('project', 'Project'),
    ('quiz', 'Quiz'),
    ('exam', 'Examination'),
]


def _get_lecturer_courses(user):
    if user.role == 'lecturer':
        try:
            return Course.objects.filter(lecturer=user.lecturer_profile, is_active=True)
        except Exception:
            return Course.objects.none()
    return Course.objects.filter(is_active=True)


@login_required
def marks_dashboard(request):
    """Main marks management dashboard for lecturers."""
    if request.user.role not in ('lecturer', 'admin') and not request.user.is_staff:
        messages.error(request, "Access denied.")
        return redirect('/dashboard/')

    courses = _get_lecturer_courses(request.user)
    recent_uploads = MarkUploadBatch.objects.filter(
        uploaded_by=request.user
    ).select_related('course').order_by('-created_at')[:10]

    # Stats per course
    course_stats = []
    for course in courses:
        entry_count = MarkEntry.objects.filter(course=course).count()
        student_count = course.enrollments.filter(is_active=True).count()
        avg = MarkEntry.objects.filter(course=course).aggregate(
            avg=Avg('score')
        )['avg'] or 0
        course_stats.append({
            'course': course,
            'entries': entry_count,
            'students': student_count,
            'coverage': round(entry_count / max(student_count, 1) * 100),
            'avg': round(float(avg), 1),
        })

    return render(request, 'marks/dashboard.html', {
        'courses': courses,
        'course_stats': course_stats,
        'recent_uploads': recent_uploads,
        'mark_types': MARK_TYPES,
    })


@login_required
def enter_marks(request, course_code):
    """Manual mark entry — one student at a time or as a list."""
    if request.user.role not in ('lecturer', 'admin') and not request.user.is_staff:
        messages.error(request, "Access denied.")
        return redirect('/dashboard/')

    course = get_object_or_404(Course, code=course_code, is_active=True)
    enrollments = course.enrollments.filter(
        is_active=True
    ).select_related('student__user').order_by('student__student_id')

    academic_year = get_academic_year()
    selected_type = request.GET.get('mark_type', 'ca')
    semester = request.GET.get('semester', 'Semester 1')

    # Existing marks for this combination
    existing = {}
    for me in MarkEntry.objects.filter(
        course=course,
        mark_type=selected_type,
        academic_year=academic_year,
        semester=semester,
    ):
        existing[me.student_id] = me

    if request.method == 'POST':
        mark_type = request.POST.get('mark_type', 'ca')
        semester = request.POST.get('semester', 'Semester 1')
        saved = 0
        errors = []

        for enrollment in enrollments:
            student = enrollment.student
            raw_score = request.POST.get(f'score_{student.id}', '').strip()
            remarks = request.POST.get(f'remarks_{student.id}', '').strip()

            if not raw_score:
                continue  # lecturer left it blank — skip

            try:
                score = float(raw_score)
                if not (0 <= score <= 20):
                    errors.append(
                        f"{student.user.get_full_name()}: score {score} out of range."
                    )
                    continue
            except ValueError:
                errors.append(
                    f"{student.user.get_full_name()}: invalid score '{raw_score}'."
                )
                continue

            MarkEntry.objects.update_or_create(
                student=student,
                course=course,
                mark_type=mark_type,
                academic_year=academic_year,
                semester=semester,
                defaults={
                    'score': score,
                    'max_score': 20,
                    'remarks': remarks,
                    'entered_by': request.user,
                }
            )
            saved += 1

        if saved:
            messages.success(request, f"✅ {saved} mark(s) saved successfully!")
        if errors:
            for e in errors:
                messages.warning(request, e)

        # Notify students of new marks
        _notify_students_marks(course, mark_type, request.user)

        return redirect(
            f"/marks/{course_code}/enter/?mark_type={mark_type}&semester={semester}"
        )

    return render(request, 'marks/enter.html', {
        'course': course,
        'enrollments': enrollments,
        'existing': existing,
        'mark_types': MARK_TYPES,
        'selected_type': selected_type,
        'semester': semester,
        'academic_year': academic_year,
        'semesters': ['Semester 1', 'Semester 2', 'Annual'],
    })


@login_required
def upload_marks(request, course_code):
    """Bulk Excel upload of marks."""
    if request.user.role not in ('lecturer', 'admin') and not request.user.is_staff:
        messages.error(request, "Access denied.")
        return redirect('/dashboard/')

    course = get_object_or_404(Course, code=course_code, is_active=True)

    if request.method == 'POST':
        uploaded_file = request.FILES.get('excel_file')
        mark_type = request.POST.get('mark_type', 'ca')
        academic_year = request.POST.get('academic_year', get_academic_year())
        semester = request.POST.get('semester', 'Semester 1')

        if not uploaded_file:
            messages.error(request, "Please select an Excel file to upload.")
            return redirect(f"/marks/{course_code}/upload/")

        if not uploaded_file.name.endswith(('.xlsx', '.xls')):
            messages.error(request, "Only Excel files (.xlsx or .xls) are accepted.")
            return redirect(f"/marks/{course_code}/upload/")

        # Create batch record
        batch = MarkUploadBatch.objects.create(
            uploaded_by=request.user,
            course=course,
            mark_type=mark_type,
            file=uploaded_file,
            academic_year=academic_year,
            semester=semester,
        )

        # Process synchronously (for simplicity — can be moved to Celery task)
        result = process_marks_excel(batch)

        messages.success(
            request,
            f"✅ Upload complete! {result['success']} marks saved, "
            f"{result['failed']} failed."
        )
        if result['errors']:
            for err in result['errors'][:5]:
                messages.warning(request, err)
            if len(result['errors']) > 5:
                messages.warning(
                    request,
                    f"... and {len(result['errors']) - 5} more errors. "
                    f"Check the upload log for details."
                )

        _notify_students_marks(course, mark_type, request.user)
        return redirect('marks:course_marks', course_code=course_code)

    return render(request, 'marks/upload.html', {
        'course': course,
        'mark_types': MARK_TYPES,
        'academic_year': get_academic_year(),
        'semesters': ['Semester 1', 'Semester 2', 'Annual'],
    })


@login_required
def download_template(request, course_code):
    """Download pre-filled Excel template with enrolled students."""
    course = get_object_or_404(Course, code=course_code, is_active=True)
    mark_type = request.GET.get('mark_type', 'ca')

    output = generate_marks_template(course, mark_type)

    filename = f"SmartLearn_{course.code}_{mark_type}_marks_template.xlsx"
    response = HttpResponse(
        output.getvalue(),
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    return response


@login_required
def course_marks(request, course_code):
    """View all marks for a specific course — lecturer view."""
    if request.user.role not in ('lecturer', 'admin') and not request.user.is_staff:
        messages.error(request, "Access denied.")
        return redirect('/dashboard/')

    course = get_object_or_404(Course, code=course_code, is_active=True)
    mark_type = request.GET.get('mark_type', '')
    academic_year = request.GET.get('academic_year', get_academic_year())
    semester = request.GET.get('semester', 'Semester 1')

    marks_qs = MarkEntry.objects.filter(
        course=course,
        academic_year=academic_year,
        semester=semester,
    ).select_related('student__user')

    if mark_type:
        marks_qs = marks_qs.filter(mark_type=mark_type)

    # Pivot: student → {mark_type: score}
    students_data = {}
    all_types_in_data = set()

    for mark in marks_qs:
        sid = mark.student.student_id
        if sid not in students_data:
            students_data[sid] = {
                'student': mark.student,
                'scores': {},
            }
        students_data[sid]['scores'][mark.mark_type] = mark
        all_types_in_data.add(mark.mark_type)

    # Add enrolled students with no marks yet
    for e in course.enrollments.filter(is_active=True).select_related('student__user'):
        sid = e.student.student_id
        if sid not in students_data:
            students_data[sid] = {'student': e.student, 'scores': {}}

    # Summary stats
    stats = marks_qs.aggregate(
        avg=Avg('score'),
        total=Count('id'),
    )

    return render(request, 'marks/course_marks.html', {
        'course': course,
        'students_data': list(students_data.values()),
        'all_types': sorted(all_types_in_data),
        'mark_types': MARK_TYPES,
        'selected_type': mark_type,
        'academic_year': academic_year,
        'semester': semester,
        'semesters': ['Semester 1', 'Semester 2', 'Annual'],
        'stats': stats,
    })


@login_required
def my_marks(request):
    """Student view — see all their own marks."""
    if request.user.role != 'student':
        messages.error(request, "This page is for students only.")
        return redirect('/dashboard/')

    try:
        profile = request.user.student_profile
    except StudentProfile.DoesNotExist:
        profile = StudentProfile.objects.create(user=request.user)

    marks = MarkEntry.objects.filter(
        student=profile
    ).select_related('course').order_by('course__code', 'mark_type')

    # Group by course
    by_course = {}
    for mark in marks:
        code = mark.course.code
        if code not in by_course:
            by_course[code] = {'course': mark.course, 'marks': []}
        by_course[code]['marks'].append(mark)

    return render(request, 'marks/my_marks.html', {
        'by_course': list(by_course.values()),
        'total_marks': marks.count(),
    })


@login_required
def export_marks_excel(request, course_code):
    """Export all marks for a course as Excel — for lecturer download."""
    if request.user.role not in ('lecturer', 'admin') and not request.user.is_staff:
        messages.error(request, "Access denied.")
        return redirect('/dashboard/')

    course = get_object_or_404(Course, code=course_code)
    academic_year = request.GET.get('academic_year', get_academic_year())
    semester = request.GET.get('semester', 'Semester 1')

    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment
    import io

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = f"{course.code} Marks"

    header_fill = PatternFill(start_color='1e1b4b', end_color='1e1b4b', fill_type='solid')
    header_font = Font(bold=True, color='FFFFFF')

    headers = ['Student ID', 'Name', 'Mark Type', 'Score /20', 'Grade', 'Remarks', 'Academic Year', 'Semester']
    for col, h in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=h)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal='center')

    marks = MarkEntry.objects.filter(
        course=course, academic_year=academic_year, semester=semester
    ).select_related('student__user').order_by('student__student_id', 'mark_type')

    for row_idx, mark in enumerate(marks, start=2):
        ws.cell(row=row_idx, column=1, value=mark.student.student_id)
        ws.cell(row=row_idx, column=2, value=mark.student.user.get_full_name())
        ws.cell(row=row_idx, column=3, value=mark.get_mark_type_display())
        ws.cell(row=row_idx, column=4, value=float(mark.score))
        ws.cell(row=row_idx, column=5, value=mark.grade_letter)
        ws.cell(row=row_idx, column=6, value=mark.remarks)
        ws.cell(row=row_idx, column=7, value=mark.academic_year)
        ws.cell(row=row_idx, column=8, value=mark.semester)

    for col in ws.columns:
        max_len = max((len(str(c.value or '')) for c in col), default=10)
        ws.column_dimensions[col[0].column_letter].width = min(max_len + 4, 40)

    output = io.BytesIO()
    wb.save(output)
    output.seek(0)

    filename = f"SmartLearn_{course.code}_{academic_year}_{semester}_marks.xlsx"
    response = HttpResponse(
        output.getvalue(),
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    return response


def _notify_students_marks(course, mark_type, entered_by):
    """Send in-app notification to enrolled students when marks are posted."""
    from apps.notifications.models import Notification
    from apps.courses.models import Enrollment
    type_label = dict(MARK_TYPES).get(mark_type, mark_type.upper())
    enrollments = Enrollment.objects.filter(
        course=course, is_active=True
    ).select_related('student__user')
    for e in enrollments:
        Notification.objects.create(
            user=e.student.user,
            title=f"📊 New Marks Posted: {course.code}",
            message=f"{type_label} marks for {course.title} have been published by "
                    f"{entered_by.get_full_name()}. Check your marks now.",
            notif_type='success',
            link='/marks/my/',
        )
