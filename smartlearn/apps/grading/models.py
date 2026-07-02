from django.db import models
from apps.students.models import StudentProfile
from apps.courses.models import Course
from core.constants import GRADE_CHOICES


class GradeReport(models.Model):
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='grade_reports')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='grade_reports')
    academic_year = models.CharField(max_length=10)
    semester = models.CharField(max_length=20, default='Semester 1')
    assignment_score = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    exam_score = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    attendance_score = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    total_score = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    grade = models.CharField(max_length=2, choices=GRADE_CHOICES, blank=True)
    remarks = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['student', 'course', 'academic_year', 'semester']
        ordering = ['-academic_year']

    def __str__(self):
        return f"{self.student.student_id} - {self.course.code}: {self.grade}"

    def save(self, *args, **kwargs):
        # Weighted: 30% assignment, 50% exam, 20% attendance
        self.total_score = (
            self.assignment_score * 0.30 +
            self.exam_score * 0.50 +
            self.attendance_score * 0.20
        )
        score = self.total_score
        if score >= 16:
            self.grade = 'A'
        elif score >= 14:
            self.grade = 'B'
        elif score >= 12:
            self.grade = 'C'
        elif score >= 10:
            self.grade = 'D'
        else:
            self.grade = 'F'
        super().save(*args, **kwargs)
