from django.db import models
from apps.accounts.models import CustomUser
from apps.courses.models import Course


class PlatformStat(models.Model):
    date = models.DateField(auto_now_add=True, unique=True)
    total_users = models.PositiveIntegerField(default=0)
    total_students = models.PositiveIntegerField(default=0)
    total_lecturers = models.PositiveIntegerField(default=0)
    total_courses = models.PositiveIntegerField(default=0)
    active_sessions = models.PositiveIntegerField(default=0)
    payments_today = models.DecimalField(max_digits=14, decimal_places=2, default=0)

    class Meta:
        ordering = ['-date']

    def __str__(self):
        return f"Stats for {self.date}"


class AIUsageLog(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True)
    feature = models.CharField(max_length=50)
    tokens_used = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
