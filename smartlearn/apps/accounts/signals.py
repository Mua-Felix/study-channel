from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import CustomUser


@receiver(post_save, sender=CustomUser)
def create_role_profile(sender, instance, created, **kwargs):
    """
    When a new user is created, automatically create the matching profile.
    This means: register as student → StudentProfile created instantly.
    To modify which roles get auto-profiles, add/remove blocks below.
    """
    if not created:
        return  # Only run on new user creation, not updates

    if instance.role == 'student':
        from apps.students.models import StudentProfile
        StudentProfile.objects.get_or_create(user=instance)

    elif instance.role == 'lecturer':
        from apps.lecturers.models import LecturerProfile
        LecturerProfile.objects.get_or_create(user=instance)

    elif instance.role == 'parent':
        from apps.parents.models import ParentProfile
        ParentProfile.objects.get_or_create(user=instance)
