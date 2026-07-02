from django.db import models
from apps.accounts.models import CustomUser
from apps.courses.models import Course
from apps.students.models import StudentProfile


class MarkEntry(models.Model):
    """
    Single mark record for one student in one course.
    Supports CA (Continuous Assessment) and Exam marks separately.
    Cameroonian grading: 0–20 scale.
    """
    MARK_TYPE_CHOICES = [
        ('ca', 'Continuous Assessment (CA)'),
        ('exam', 'Examination'),
        ('ca1', 'CA 1'),
        ('ca2', 'CA 2'),
        ('ca3', 'CA 3'),
        ('midterm', 'Mid-Term Exam'),
        ('final', 'Final Exam'),
        ('practical', 'Practical/Lab'),
        ('project', 'Project'),
        ('quiz', 'Quiz'),
    ]

    student = models.ForeignKey(
        StudentProfile, on_delete=models.CASCADE, related_name='mark_entries'
    )
    course = models.ForeignKey(
        Course, on_delete=models.CASCADE, related_name='mark_entries'
    )
    mark_type = models.CharField(max_length=20, choices=MARK_TYPE_CHOICES)
    score = models.DecimalField(
        max_digits=5, decimal_places=2,
        help_text="Score out of max_score (Cameroonian scale 0–20)"
    )
    max_score = models.DecimalField(max_digits=5, decimal_places=2, default=20)
    academic_year = models.CharField(max_length=10, default='2024/2025')
    semester = models.CharField(max_length=20, default='Semester 1')
    remarks = models.CharField(max_length=300, blank=True)
    entered_by = models.ForeignKey(
        CustomUser, on_delete=models.SET_NULL, null=True,
        related_name='marks_entered'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['student', 'course', 'mark_type', 'academic_year', 'semester']
        ordering = ['course', 'mark_type', 'student__student_id']
        verbose_name = 'Mark Entry'
        verbose_name_plural = 'Mark Entries'

    def __str__(self):
        return (
            f"{self.student.student_id} | {self.course.code} | "
            f"{self.get_mark_type_display()} | {self.score}/{self.max_score}"
        )

    @property
    def score_out_of_20(self):
        """Normalise score to /20 (Cameroonian standard)."""
        if self.max_score and self.max_score != 20:
            return round(float(self.score) / float(self.max_score) * 20, 2)
        return float(self.score)

    @property
    def grade_letter(self):
        s = self.score_out_of_20
        if s >= 16: return 'A'
        if s >= 14: return 'B'
        if s >= 12: return 'C'
        if s >= 10: return 'D'
        return 'F'

    @property
    def is_pass(self):
        return self.score_out_of_20 >= 10


class MarkUploadBatch(models.Model):
    """Tracks bulk Excel uploads of marks."""
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]

    uploaded_by = models.ForeignKey(
        CustomUser, on_delete=models.CASCADE, related_name='mark_uploads'
    )
    course = models.ForeignKey(
        Course, on_delete=models.CASCADE, related_name='mark_uploads'
    )
    mark_type = models.CharField(max_length=20)
    file = models.FileField(upload_to='marks/uploads/')
    academic_year = models.CharField(max_length=10)
    semester = models.CharField(max_length=20)
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='pending')
    records_total = models.PositiveIntegerField(default=0)
    records_success = models.PositiveIntegerField(default=0)
    records_failed = models.PositiveIntegerField(default=0)
    errors_log = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Upload by {self.uploaded_by.get_full_name()} | {self.course.code} | {self.mark_type}"
