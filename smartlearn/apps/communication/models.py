from django.db import models
from apps.accounts.models import CustomUser


class Message(models.Model):
    sender = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='sent_messages')
    recipient = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='received_messages')
    subject = models.CharField(max_length=200, blank=True)
    body = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.sender} → {self.recipient}: {self.subject}"


class Announcement(models.Model):
    AUDIENCE_CHOICES = [
        ('all', 'All Users'), ('students', 'Students'),
        ('lecturers', 'Lecturers'), ('parents', 'Parents'),
    ]
    title = models.CharField(max_length=200)
    content = models.TextField()
    audience = models.CharField(max_length=15, choices=AUDIENCE_CHOICES, default='all')
    created_by = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} → {self.audience}"
