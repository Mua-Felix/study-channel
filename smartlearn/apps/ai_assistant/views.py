import json
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.conf import settings
from .models import AIConversation, AIMessage
from .tutor import chat_with_ai, generate_quiz_with_ai
from apps.courses.models import Course
from apps.lms.models import Quiz, QuizQuestion
from apps.students.models import StudentProfile


@login_required
def ai_home(request):
    conversations = AIConversation.objects.filter(
        user=request.user, is_active=True
    ).order_by('-updated_at')[:10]
    courses = Course.objects.filter(is_active=True)
    return render(request, 'ai_assistant/home.html', {
        'conversations': conversations,
        'courses': courses,
    })


@login_required
def start_conversation(request):
    if request.method == 'POST':
        feature = request.POST.get('feature', 'tutor')
        course_id = request.POST.get('course_id', '')
        title = request.POST.get('title', 'New Conversation')
        course = None
        if course_id:
            try:
                course = Course.objects.get(pk=course_id)
                title = f"{course.code} – {feature.replace('_', ' ').title()}"
            except Course.DoesNotExist:
                pass
        conv = AIConversation.objects.create(
            user=request.user,
            feature=feature,
            course=course,
            title=title,
        )
        return redirect('ai:chat', conv_id=conv.pk)
    return redirect('ai:home')


@login_required
def chat_view(request, conv_id):
    conversation = get_object_or_404(AIConversation, pk=conv_id, user=request.user)
    messages_list = AIMessage.objects.filter(conversation=conversation).order_by('created_at')
    courses = Course.objects.filter(is_active=True)
    return render(request, 'ai_assistant/chat.html', {
        'conversation': conversation,
        'messages': messages_list,
        'courses': courses,
    })


@login_required
@require_POST
def send_message(request, conv_id):
    conversation = get_object_or_404(AIConversation, pk=conv_id, user=request.user)
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON.'}, status=400)

    user_message = data.get('message', '').strip()
    if not user_message:
        return JsonResponse({'error': 'Empty message.'}, status=400)

    response_text, error = chat_with_ai(
        conversation_id=conv_id,
        user_message=user_message,
        user=request.user,
        feature=conversation.feature,
        course=conversation.course,
    )
    if error:
        return JsonResponse({'error': error}, status=500)
    return JsonResponse({'response': response_text})


@login_required
def generate_quiz_view(request):
    if request.user.role not in ('lecturer', 'admin') and not request.user.is_staff:
        messages.error(request, "Only lecturers can generate AI quizzes.")
        return redirect('ai:home')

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
        course_id = request.POST.get('course_id')
        topic = request.POST.get('topic', '').strip()
        num_q = int(request.POST.get('num_questions', 5))
        difficulty = request.POST.get('difficulty', 'medium')

        if not topic:
            messages.error(request, "Please enter a topic.")
            return render(request, 'ai_assistant/generate_quiz.html', {'courses': courses})

        course = get_object_or_404(Course, pk=course_id)
        data, error = generate_quiz_with_ai(course, topic, num_q, difficulty)

        if error:
            messages.error(request, f"AI Quiz generation failed: {error}")
            return render(request, 'ai_assistant/generate_quiz.html', {'courses': courses})

        quiz = Quiz.objects.create(
            course=course,
            title=f"AI Quiz: {topic}",
            description=f"AI-generated quiz on '{topic}' ({difficulty} difficulty)",
            ai_generated=True,
        )
        for q in data.get('questions', []):
            QuizQuestion.objects.create(
                quiz=quiz,
                question_text=q.get('question', ''),
                option_a=q.get('options', {}).get('A', ''),
                option_b=q.get('options', {}).get('B', ''),
                option_c=q.get('options', {}).get('C', ''),
                option_d=q.get('options', {}).get('D', ''),
                correct_answer=q.get('answer', 'A'),
                explanation=q.get('explanation', ''),
            )
        messages.success(
            request,
            f"✅ AI Quiz '{quiz.title}' created with {quiz.questions.count()} questions!"
        )
        return redirect('lms:quiz_list', course_code=course.code)

    return render(request, 'ai_assistant/generate_quiz.html', {'courses': courses})


@login_required
def progress_insights(request):
    if request.user.role != 'student':
        messages.error(request, "Progress insights are for students only.")
        return redirect('ai:home')

    try:
        profile = request.user.student_profile
    except StudentProfile.DoesNotExist:
        profile = StudentProfile.objects.create(user=request.user)

    from apps.attendance.models import AttendanceRecord
    from apps.assignments.models import Submission

    enrollments = profile.enrollments.filter(is_active=True).select_related('course')
    attendance_rate = AttendanceRecord.get_student_rate(profile)
    submissions = Submission.objects.filter(student=profile, status='graded')
    scores = [s.marks_obtained for s in submissions if s.marks_obtained is not None]
    avg_score = round(sum(scores) / len(scores), 1) if scores else 0

    insight = None
    if request.method == 'POST':
        if not settings.ANTHROPIC_API_KEY:
            messages.error(request, "AI insights require ANTHROPIC_API_KEY in your .env file.")
        else:
            import anthropic
            summary = (
                f"Student: {request.user.get_full_name()}\n"
                f"Level: {profile.level or 'N/A'}\n"
                f"Department: {profile.department or 'N/A'}\n"
                f"Enrolled courses: {enrollments.count()}\n"
                f"Attendance rate: {attendance_rate}%\n"
                f"Average assignment score: {avg_score}/100\n"
                f"Graded assignments completed: {submissions.count()}"
            )
            try:
                client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
                resp = client.messages.create(
                    model="claude-sonnet-4-6",
                    max_tokens=800,
                    system=(
                        "You are SmartLearn AI — a supportive academic advisor for Cameroonian students. "
                        "Analyze performance data and give 3-5 specific, actionable recommendations "
                        "in friendly, encouraging language. Use the Cameroonian grading context where relevant."
                    ),
                    messages=[{
                        'role': 'user',
                        'content': f"Analyze my academic progress:\n{summary}"
                    }]
                )
                insight = resp.content[0].text
            except Exception as e:
                messages.error(request, f"AI error: {e}")

    return render(request, 'ai_assistant/progress.html', {
        'profile': profile,
        'enrollments': enrollments,
        'attendance_rate': attendance_rate,
        'avg_score': avg_score,
        'insight': insight,
    })
