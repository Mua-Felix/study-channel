import uuid
from django.db import models
from apps.accounts.models import CustomUser
from apps.courses.models import Course


class LiveClass(models.Model):
    STATUS_CHOICES = [
        ('scheduled', 'Scheduled'),
        ('live', 'Live Now'),
        ('ended', 'Ended'),
        ('cancelled', 'Cancelled'),
    ]

    room_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='live_classes')
    host = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='hosted_classes')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    scheduled_at = models.DateTimeField()
    started_at = models.DateTimeField(null=True, blank=True)
    ended_at = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='scheduled')
    max_participants = models.PositiveIntegerField(default=100)
    allow_chat = models.BooleanField(default=True)
    allow_hand_raise = models.BooleanField(default=True)
    # Auto-attendance: mark present for students who join
    auto_attendance = models.BooleanField(
        default=True,
        help_text="Automatically mark attendance for students who join the live class"
    )
    attendance_threshold_minutes = models.PositiveIntegerField(
        default=15,
        help_text="Minimum minutes a student must attend to be marked present"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-scheduled_at']
        verbose_name = 'Live Class'
        verbose_name_plural = 'Live Classes'

    def __str__(self):
        return f"{self.course.code}: {self.title} [{self.status}]"

    def get_room_id(self):
        return str(self.room_id)

    def active_participant_count(self):
        return self.participants.filter(left_at__isnull=True).count()

    def total_participant_count(self):
        return self.participants.values('user').distinct().count()


class ClassParticipant(models.Model):
    ROLE_CHOICES = [('host', 'Host'), ('student', 'Student'), ('guest', 'Guest')]

    live_class = models.ForeignKey(LiveClass, on_delete=models.CASCADE, related_name='participants')
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='class_participations')
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='student')
    joined_at = models.DateTimeField(auto_now_add=True)
    left_at = models.DateTimeField(null=True, blank=True)
    hand_raised = models.BooleanField(default=False)
    is_muted = models.BooleanField(default=False)
    attendance_marked = models.BooleanField(
        default=False,
        help_text="True once attendance has been recorded in the attendance module"
    )

    class Meta:
        ordering = ['joined_at']

    def __str__(self):
        return f"{self.user.get_full_name()} in {self.live_class.title}"

    def duration_minutes(self):
        """How many minutes this participant was in the class."""
        if not self.left_at:
            from django.utils import timezone
            end = timezone.now()
        else:
            end = self.left_at
        delta = end - self.joined_at
        return int(delta.total_seconds() / 60)


class ClassChatMessage(models.Model):
    live_class = models.ForeignKey(LiveClass, on_delete=models.CASCADE, related_name='chat_messages')
    sender = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='class_chat_messages')
    message = models.TextField()
    is_pinned = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"{self.sender.get_full_name()}: {self.message[:50]}"


class ClassHandRaise(models.Model):
    live_class = models.ForeignKey(LiveClass, on_delete=models.CASCADE, related_name='hand_raises')
    student = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='hand_raises')
    raised_at = models.DateTimeField(auto_now_add=True)
    acknowledged = models.BooleanField(default=False)
    acknowledged_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['raised_at']

    def __str__(self):
        return f"{self.student.get_full_name()} raised hand in {self.live_class.title}"
