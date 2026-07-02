from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .models import LearningMaterial, Quiz, QuizQuestion, QuizAttempt, StudentProgress
from apps.courses.models import Course
from apps.students.models import StudentProfile


@login_required
def course_materials(request, course_code):
    course = get_object_or_404(Course, code=course_code, is_active=True)
    materials = LearningMaterial.objects.filter(course=course, is_active=True)
    progress = {}
    if request.user.role == 'student':
        try:
            profile = request.user.student_profile
        except StudentProfile.DoesNotExist:
            profile = StudentProfile.objects.create(user=request.user)
        for p in StudentProgress.objects.filter(student=profile, course=course):
            progress[p.material_id] = p.completed
    return render(request, 'lms/materials.html', {
        'course': course,
        'materials': materials,
        'progress': progress,
    })


@login_required
def material_detail(request, pk):
    material = get_object_or_404(LearningMaterial, pk=pk)
    if request.user.role == 'student':
        try:
            profile = request.user.student_profile
        except StudentProfile.DoesNotExist:
            profile = StudentProfile.objects.create(user=request.user)
        # Mark material as completed when student opens it
        StudentProgress.objects.update_or_create(
            student=profile,
            material=material,
            defaults={
                'completed': True,
                'completed_at': timezone.now(),
                'course': material.course,
            }
        )
    return render(request, 'lms/material_detail.html', {'material': material})


@login_required
def quiz_list(request, course_code):
    course = get_object_or_404(Course, code=course_code, is_active=True)
    quizzes = Quiz.objects.filter(course=course, is_active=True)
    return render(request, 'lms/quizzes.html', {
        'course': course,
        'quizzes': quizzes,
    })


@login_required
def take_quiz(request, quiz_id):
    quiz = get_object_or_404(Quiz, pk=quiz_id, is_active=True)
    questions = quiz.questions.all()

    if request.method == 'POST' and request.user.role == 'student':
        try:
            profile = request.user.student_profile
        except StudentProfile.DoesNotExist:
            profile = StudentProfile.objects.create(user=request.user)

        total = questions.count()
        correct = 0
        for q in questions:
            answer = request.POST.get(f'q_{q.id}')
            if answer == q.correct_answer:
                correct += 1

        score = round((correct / total * 100), 1) if total else 0
        attempt = QuizAttempt.objects.create(
            quiz=quiz,
            student=profile,
            score=score,
            is_passed=(score >= quiz.pass_score),
            completed_at=timezone.now(),
        )
        messages.success(request, f"Quiz submitted! You scored {score}%")
        return redirect('lms:quiz_result', pk=attempt.pk)

    return render(request, 'lms/take_quiz.html', {
        'quiz': quiz,
        'questions': questions,
    })


@login_required
def quiz_result(request, pk):
    attempt = get_object_or_404(QuizAttempt, pk=pk)
    return render(request, 'lms/quiz_result.html', {'attempt': attempt})
