from django.db import models
from apps.accounts.models import CustomUser
from core.utils.id_generator import generate_student_id
from core.constants import CAMEROON_REGIONS


class StudentProfile(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name='student_profile')
    student_id = models.CharField(max_length=20, unique=True, blank=True)
    department = models.CharField(max_length=100, blank=True)
    level = models.CharField(max_length=20, blank=True, help_text="e.g. L1, L2, L3, M1, M2")
    region = models.CharField(max_length=30, choices=CAMEROON_REGIONS, blank=True)
    address = models.TextField(blank=True)
    enrollment_date = models.DateField(auto_now_add=True)
    is_active = models.BooleanField(default=True)
    gpa = models.DecimalField(max_digits=4, decimal_places=2, default=0.00)
    notes = models.TextField(blank=True)

    class Meta:
        verbose_name = 'Student Profile'
        verbose_name_plural = 'Student Profiles'
        ordering = ['student_id']

    def __str__(self):
        return f"{self.student_id} - {self.user.get_full_name()}"

    def save(self, *args, **kwargs):
        if not self.student_id:
            self.student_id = generate_student_id()
        super().save(*args, **kwargs)
