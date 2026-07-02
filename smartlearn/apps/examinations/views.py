from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Examination, ExamResult
from apps.courses.models import Course
from apps.students.models import StudentProfile


@login_required
def exam_list(request):
    if request.user.role == 'student':
        try:
            profile = request.user.student_profile
        except StudentProfile.DoesNotExist:
            profile = StudentProfile.objects.create(user=request.user)
        enrolled_courses = profile.enrollments.filter(
            is_active=True
        ).values_list('course_id', flat=True)
        exams = Examination.objects.filter(
            course__in=enrolled_courses
        ).select_related('course').order_by('-date')

    elif request.user.role == 'lecturer':
        try:
            exams = Examination.objects.filter(
                course__lecturer=request.user.lecturer_profile
            ).select_related('course').order_by('-date')
        except Exception:
            exams = Examination.objects.none()
    else:
        exams = Examination.objects.all().select_related('course').order_by('-date')

    return render(request, 'examinations/list.html', {'exams': exams})


@login_required
def exam_detail(request, exam_code):
    exam = get_object_or_404(Examination, exam_code=exam_code)
    result = None
    if request.user.role == 'student':
        try:
            profile = request.user.student_profile
            result = ExamResult.objects.filter(exam=exam, student=profile).first()
        except StudentProfile.DoesNotExist:
            pass
    return render(request, 'examinations/detail.html', {
        'exam': exam,
        'result': result,
    })


@login_required
def create_exam(request):
    if request.user.role not in ('lecturer', 'admin') and not request.user.is_staff:
        messages.error(request, "Access denied.")
        return redirect('examinations:list')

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
        course = get_object_or_404(Course, pk=request.POST.get('course'))
        Examination.objects.create(
            course=course,
            title=request.POST.get('title', ''),
            exam_type=request.POST.get('exam_type', 'midterm'),
            date=request.POST.get('date'),
            duration_minutes=int(request.POST.get('duration_minutes', 120)),
            venue=request.POST.get('venue', ''),
            total_marks=int(request.POST.get('total_marks', 100)),
            pass_mark=int(request.POST.get('pass_mark', 50)),
            instructions=request.POST.get('instructions', ''),
        )
        messages.success(request, "Examination scheduled successfully!")
        return redirect('examinations:list')

    return render(request, 'examinations/create.html', {'courses': courses})
