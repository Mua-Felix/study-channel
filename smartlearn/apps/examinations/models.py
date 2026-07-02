from django.db import models
from apps.courses.models import Course
from apps.students.models import StudentProfile
from core.utils.id_generator import generate_exam_code


class Examination(models.Model):
    TYPE_CHOICES = [('midterm', 'Midterm'), ('final', 'Final'), ('quiz', 'Quiz'), ('practical', 'Practical')]
    STATUS_CHOICES = [('scheduled', 'Scheduled'), ('ongoing', 'Ongoing'), ('completed', 'Completed'), ('cancelled', 'Cancelled')]

    exam_code = models.CharField(max_length=20, unique=True, blank=True)
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='examinations')
    title = models.CharField(max_length=200)
    exam_type = models.CharField(max_length=15, choices=TYPE_CHOICES, default='midterm')
    date = models.DateTimeField()
    duration_minutes = models.PositiveIntegerField(default=120)
    venue = models.CharField(max_length=200, blank=True)
    total_marks = models.PositiveIntegerField(default=100)
    pass_mark = models.PositiveIntegerField(default=50)
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='scheduled')
    instructions = models.TextField(blank=True)
    ai_disabled = models.BooleanField(default=True, help_text="Disable AI assistant during this exam")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date']

    def __str__(self):
        return f"{self.exam_code} - {self.title}"

    def save(self, *args, **kwargs):
        if not self.exam_code:
            self.exam_code = generate_exam_code()
        super().save(*args, **kwargs)


class ExamResult(models.Model):
    exam = models.ForeignKey(Examination, on_delete=models.CASCADE, related_name='results')
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='exam_results')
    marks_obtained = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    is_passed = models.BooleanField(default=False)
    remarks = models.TextField(blank=True)
    graded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['exam', 'student']

    def __str__(self):
        return f"{self.student.student_id} - {self.exam.title}: {self.marks_obtained}"

    def save(self, *args, **kwargs):
        self.is_passed = self.marks_obtained >= self.exam.pass_mark
        super().save(*args, **kwargs)
