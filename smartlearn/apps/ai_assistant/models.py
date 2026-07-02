from django.db import models
from apps.accounts.models import CustomUser
from apps.courses.models import Course


class AIConversation(models.Model):
    FEATURE_CHOICES = [
        ('tutor', 'Student Tutor'),
        ('quiz_gen', 'Quiz Generator'),
        ('progress', 'Progress Insights'),
        ('grading', 'AI Grading'),
        ('lecturer', 'Lecturer Assistant'),
        ('parent', 'Parent Assistant'),
        ('admin', 'Admin Assistant'),
    ]
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='ai_conversations')
    feature = models.CharField(max_length=20, choices=FEATURE_CHOICES, default='tutor')
    course = models.ForeignKey(Course, on_delete=models.SET_NULL, null=True, blank=True)
    title = models.CharField(max_length=200, default='New Conversation')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['-updated_at']

    def __str__(self):
        return f"{self.user.username} - {self.feature} - {self.title}"


class AIMessage(models.Model):
    ROLE_CHOICES = [('user', 'User'), ('assistant', 'Assistant')]
    conversation = models.ForeignKey(AIConversation, on_delete=models.CASCADE, related_name='messages')
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)
    content = models.TextField()
    tokens_used = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"{self.role}: {self.content[:60]}"
