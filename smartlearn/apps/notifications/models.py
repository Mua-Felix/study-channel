from django.db import models
from apps.accounts.models import CustomUser


class Notification(models.Model):
    TYPE_CHOICES = [
        ('info', 'Info'), ('success', 'Success'),
        ('warning', 'Warning'), ('danger', 'Danger'),
    ]
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='notifications')
    title = models.CharField(max_length=200)
    message = models.TextField()
    notif_type = models.CharField(max_length=10, choices=TYPE_CHOICES, default='info')
    is_read = models.BooleanField(default=False)
    link = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username}: {self.title}"


def notify(user, title, message, notif_type='info', link=''):
    return Notification.objects.create(
        user=user, title=title, message=message,
        notif_type=notif_type, link=link
    )
