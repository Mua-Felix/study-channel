from django.db import models
from apps.accounts.models import CustomUser
from core.utils.id_generator import generate_lecturer_id


class LecturerProfile(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name='lecturer_profile')
    lecturer_id = models.CharField(max_length=20, unique=True, blank=True)
    department = models.CharField(max_length=100, blank=True)
    specialization = models.CharField(max_length=200, blank=True)
    qualification = models.CharField(max_length=200, blank=True)
    office = models.CharField(max_length=100, blank=True)
    office_hours = models.CharField(max_length=200, blank=True)
    is_active = models.BooleanField(default=True)
    joined_date = models.DateField(auto_now_add=True)

    class Meta:
        verbose_name = 'Lecturer Profile'
        verbose_name_plural = 'Lecturer Profiles'

    def __str__(self):
        return f"{self.lecturer_id} - {self.user.get_full_name()}"

    def save(self, *args, **kwargs):
        if not self.lecturer_id:
            self.lecturer_id = generate_lecturer_id()
        super().save(*args, **kwargs)
