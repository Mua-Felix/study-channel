from django.db import models
from apps.students.models import StudentProfile
from apps.courses.models import Course


class AttendanceSession(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='attendance_sessions')
    date = models.DateField()
    topic = models.CharField(max_length=200, blank=True)
    created_by = models.ForeignKey('accounts.CustomUser', on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['course', 'date']
        ordering = ['-date']

    def __str__(self):
        return f"{self.course.code} - {self.date}"


class AttendanceRecord(models.Model):
    STATUS_CHOICES = [('present', 'Present'), ('absent', 'Absent'), ('late', 'Late'), ('excused', 'Excused')]
    session = models.ForeignKey(AttendanceSession, on_delete=models.CASCADE, related_name='records')
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='attendance_records')
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='absent')
    remarks = models.CharField(max_length=200, blank=True)

    class Meta:
        unique_together = ['session', 'student']

    def __str__(self):
        return f"{self.student.student_id} - {self.session} - {self.status}"

    @staticmethod
    def get_student_rate(student_profile):
        total = AttendanceRecord.objects.filter(student=student_profile).count()
        if not total:
            return 0
        present = AttendanceRecord.objects.filter(student=student_profile, status__in=['present', 'late']).count()
        return round((present / total) * 100, 1)
