import anthropic
from django.conf import settings
from .models import AIConversation, AIMessage


def get_client():
    return anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)


def get_system_prompt(feature, user, course=None):
    base = f"You are SmartLearn AI, an intelligent educational assistant for a Cameroonian e-learning platform. "
    base += f"You are speaking with {user.get_full_name() or user.username} ({user.role}). "
    base += "Always be helpful, encouraging, and culturally sensitive to Cameroonian students. "
    base += "When giving examples, use Cameroonian context where relevant. "
    base += "Currency references should use FCFA. "

    if course:
        base += f"The current course context is: {course.code} - {course.title}. "

    prompts = {
        'tutor': base + (
            "You are a patient and knowledgeable tutor. Help students understand concepts, "
            "solve problems, and guide them through their learning journey. "
            "Break down complex topics, use analogies, and encourage critical thinking. "
            "Do NOT give direct answers to exam questions — guide the student to find answers themselves."
        ),
        'quiz_gen': base + (
            "You are a quiz and assessment generator. When asked, generate multiple-choice questions "
            "in this exact JSON format: {\"questions\": [{\"question\": \"...\", \"options\": {\"A\": \"...\", \"B\": \"...\", \"C\": \"...\", \"D\": \"...\"}, \"answer\": \"A\", \"explanation\": \"...\"}]}. "
            "Generate questions that test comprehension, not just memorization."
        ),
        'progress': base + (
            "You are a learning analytics assistant. Analyze student performance data and provide "
            "personalized insights, identify weaknesses, and recommend study strategies. "
            "Be specific, actionable, and encouraging."
        ),
        'grading': base + (
            "You are an AI grading assistant. Evaluate student submissions fairly and objectively. "
            "Provide detailed feedback, identify strengths and areas for improvement. "
            "Score work on a scale of 0-20 (Cameroonian grading system). "
            "Return feedback in this format: Score: X/20\nStrengths: ...\nImprovements: ...\nSuggestions: ..."
        ),
        'lecturer': base + (
            "You are an assistant for lecturers. Help create course materials, lesson plans, "
            "assessment rubrics, and educational content. Support curriculum development."
        ),
        'parent': base + (
            "You are an assistant for parents. Help them understand their child's academic progress, "
            "suggest ways to support learning at home, and answer questions about the platform."
        ),
        'admin': base + (
            "You are a platform administration assistant. Help with system management, "
            "analytics interpretation, and operational decisions."
        ),
    }
    return prompts.get(feature, prompts['tutor'])


def chat_with_ai(conversation_id, user_message, user, feature='tutor', course=None):
    """
    Send a message to Claude and get a response.
    Returns (assistant_message_text, error_message)
    """
    if not settings.ANTHROPIC_API_KEY:
        return None, "AI features require an Anthropic API key. Please configure ANTHROPIC_API_KEY in your .env file."

    try:
        conversation = AIConversation.objects.get(pk=conversation_id, user=user)
    except AIConversation.DoesNotExist:
        return None, "Conversation not found."

    # Save user message
    AIMessage.objects.create(
        conversation=conversation,
        role='user',
        content=user_message
    )

    # Build messages history for Claude
    history = AIMessage.objects.filter(conversation=conversation).order_by('created_at')
    messages = [{'role': m.role, 'content': m.content} for m in history]

    system_prompt = get_system_prompt(feature, user, course)

    try:
        client = get_client()
        response = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=1500,
            system=system_prompt,
            messages=messages,
        )
        assistant_text = response.content[0].text
        tokens = response.usage.input_tokens + response.usage.output_tokens

        # Save assistant response
        AIMessage.objects.create(
            conversation=conversation,
            role='assistant',
            content=assistant_text,
            tokens_used=tokens
        )

        # Log usage
        from apps.analytics.models import AIUsageLog
        AIUsageLog.objects.create(user=user, feature=feature, tokens_used=tokens)

        return assistant_text, None

    except anthropic.APIConnectionError:
        return None, "Could not connect to AI service. Check your internet connection."
    except anthropic.AuthenticationError:
        return None, "Invalid API key. Please check your ANTHROPIC_API_KEY in .env."
    except Exception as e:
        return None, f"AI error: {str(e)}"


def generate_quiz_with_ai(course, topic, num_questions=5, difficulty='medium'):
    """Generate quiz questions using Claude AI."""
    if not settings.ANTHROPIC_API_KEY:
        return None, "API key not configured."

    prompt = (
        f"Generate {num_questions} multiple-choice questions about '{topic}' "
        f"for the course '{course.title}' ({course.code}). "
        f"Difficulty level: {difficulty}. "
        f"Return ONLY valid JSON in this format: "
        f"{{\"questions\": [{{\"question\": \"...\", \"options\": {{\"A\": \"...\", \"B\": \"...\", \"C\": \"...\", \"D\": \"...\"}}, \"answer\": \"A\", \"explanation\": \"...\"}}]}}"
    )

    try:
        client = get_client()
        response = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=2000,
            messages=[{'role': 'user', 'content': prompt}]
        )
        text = response.content[0].text
        import json
        # Strip markdown fences if present
        text = text.replace('```json', '').replace('```', '').strip()
        data = json.loads(text)
        return data, None
    except Exception as e:
        return None, str(e)


def grade_submission_with_ai(submission_text, rubric, total_marks=20):
    """Use Claude to grade a student submission."""
    if not settings.ANTHROPIC_API_KEY:
        return None, "API key not configured."

    prompt = (
        f"Grade the following student submission using this rubric:\n\nRubric:\n{rubric}\n\n"
        f"Student Submission:\n{submission_text}\n\n"
        f"Total marks available: {total_marks} (Cameroonian grading scale).\n"
        f"Provide: Score (x/{total_marks}), Strengths, Areas for Improvement, Suggestions."
    )

    try:
        client = get_client()
        response = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=1000,
            messages=[{'role': 'user', 'content': prompt}]
        )
        return response.content[0].text, None
    except Exception as e:
        return None, str(e)
