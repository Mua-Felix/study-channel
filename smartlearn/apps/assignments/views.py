from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .models import Assignment, Submission
from apps.courses.models import Course
from apps.students.models import StudentProfile


@login_required
def assignment_list(request):
    if request.user.role == 'student':
        try:
            profile = request.user.student_profile
        except StudentProfile.DoesNotExist:
            profile = StudentProfile.objects.create(user=request.user)
        enrolled_courses = profile.enrollments.filter(
            is_active=True
        ).values_list('course_id', flat=True)
        assignments = Assignment.objects.filter(
            course__in=enrolled_courses, is_active=True
        ).select_related('course').order_by('due_date')

    elif request.user.role == 'lecturer':
        try:
            assignments = Assignment.objects.filter(
                course__lecturer=request.user.lecturer_profile,
                is_active=True
            ).select_related('course').order_by('due_date')
        except Exception:
            assignments = Assignment.objects.none()

    else:
        assignments = Assignment.objects.filter(
            is_active=True
        ).select_related('course').order_by('due_date')

    return render(request, 'assignments/list.html', {
        'assignments': assignments,
        'now': timezone.now(),
    })


@login_required
def assignment_detail(request, pk):
    assignment = get_object_or_404(Assignment, pk=pk)
    submission = None
    if request.user.role == 'student':
        try:
            profile = request.user.student_profile
            submission = Submission.objects.filter(
                assignment=assignment, student=profile
            ).first()
        except StudentProfile.DoesNotExist:
            pass
    return render(request, 'assignments/detail.html', {
        'assignment': assignment,
        'submission': submission,
    })


@login_required
def submit_assignment(request, pk):
    if request.user.role != 'student':
        messages.error(request, "Only students can submit assignments.")
        return redirect('assignments:list')

    assignment = get_object_or_404(Assignment, pk=pk, is_active=True)
    try:
        profile = request.user.student_profile
    except StudentProfile.DoesNotExist:
        profile = StudentProfile.objects.create(user=request.user)

    if request.method == 'POST':
        uploaded_file = request.FILES.get('file')
        notes = request.POST.get('notes', '').strip()
        if uploaded_file:
            status = 'late' if timezone.now() > assignment.due_date else 'submitted'
            Submission.objects.update_or_create(
                assignment=assignment,
                student=profile,
                defaults={
                    'file': uploaded_file,
                    'notes': notes,
                    'status': status,
                }
            )
            messages.success(request, "✅ Assignment submitted successfully!")
        else:
            messages.error(request, "Please upload a file before submitting.")
        return redirect('assignments:detail', pk=pk)

    return render(request, 'assignments/submit.html', {'assignment': assignment})


@login_required
def create_assignment(request):
    if request.user.role not in ('lecturer', 'admin') and not request.user.is_staff:
        messages.error(request, "Access denied.")
        return redirect('assignments:list')

    if request.user.role == 'lecturer':
        try:
            courses = Course.objects.filter(
                lecturer=request.user.lecturer_profile, is_active=True
            )
        except Exception:
            courses = Course.objects.filter(is_active=True)
    else:
        courses = Course.objects.filter(is_active=True)

    if request.method == 'POST':
        course_id = request.POST.get('course')
        title = request.POST.get('title', '').strip()
        description = request.POST.get('description', '').strip()
        due_date = request.POST.get('due_date')
        total_marks = request.POST.get('total_marks', 20)
        attached_file = request.FILES.get('file')

        if not (course_id and title and description and due_date):
            messages.error(request, "Please fill in all required fields.")
            return render(request, 'assignments/create.html', {'courses': courses})

        course = get_object_or_404(Course, pk=course_id)
        Assignment.objects.create(
            course=course,
            title=title,
            description=description,
            due_date=due_date,
            total_marks=int(total_marks),
            file=attached_file,
        )
        messages.success(request, f"Assignment '{title}' created successfully!")
        return redirect('assignments:list')

    return render(request, 'assignments/create.html', {'courses': courses})
