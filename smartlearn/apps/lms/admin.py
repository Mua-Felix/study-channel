from django.contrib import admin
from .models import LearningMaterial, Quiz, QuizQuestion, QuizAttempt, StudentProgress


@admin.register(LearningMaterial)
class LearningMaterialAdmin(admin.ModelAdmin):
    list_display = ['title', 'course', 'material_type', 'order', 'is_active']
    list_filter = ['material_type', 'is_active', 'course']


@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    list_display = ['title', 'course', 'time_limit_minutes', 'pass_score', 'ai_generated', 'is_active']
    list_filter = ['is_active', 'ai_generated']


@admin.register(QuizQuestion)
class QuizQuestionAdmin(admin.ModelAdmin):
    list_display = ['quiz', 'question_text', 'correct_answer', 'points']
    list_filter = ['correct_answer', 'quiz']


@admin.register(QuizAttempt)
class QuizAttemptAdmin(admin.ModelAdmin):
    list_display = ['student', 'quiz', 'score', 'is_passed', 'started_at']
    list_filter = ['is_passed']


@admin.register(StudentProgress)
class StudentProgressAdmin(admin.ModelAdmin):
    list_display = ['student', 'material', 'completed', 'completed_at']
    list_filter = ['completed']
