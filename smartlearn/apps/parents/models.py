from django.db import models
from apps.accounts.models import CustomUser
from apps.students.models import StudentProfile
from core.utils.id_generator import generate_parent_id


class ParentProfile(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name='parent_profile')
    parent_id = models.CharField(max_length=20, unique=True, blank=True)
    occupation = models.CharField(max_length=100, blank=True)
    address = models.TextField(blank=True)
    children = models.ManyToManyField(
        StudentProfile, related_name='parents', blank=True,
        through='ParentChildLink'
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Parent Profile'
        verbose_name_plural = 'Parent Profiles'

    def __str__(self):
        return f"{self.parent_id} - {self.user.get_full_name()}"

    def save(self, *args, **kwargs):
        if not self.parent_id:
            self.parent_id = generate_parent_id()
        super().save(*args, **kwargs)

    def get_children_count(self):
        return self.children.filter(is_active=True).count()

    def get_active_links(self):
        return self.child_links.filter(is_approved=True).select_related('child__user')


class ParentChildLink(models.Model):
    """Through model — tracks relationship type and approval status."""
    RELATIONSHIP_CHOICES = [
        ('father', 'Father'),
        ('mother', 'Mother'),
        ('guardian', 'Legal Guardian'),
        ('uncle', 'Uncle'),
        ('aunt', 'Aunt'),
        ('sibling', 'Sibling'),
        ('other', 'Other'),
    ]
    parent = models.ForeignKey(ParentProfile, on_delete=models.CASCADE, related_name='child_links')
    child = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='parent_links')
    relationship = models.CharField(max_length=20, choices=RELATIONSHIP_CHOICES, default='guardian')
    is_primary = models.BooleanField(default=False, help_text="Primary guardian for notifications")
    is_approved = models.BooleanField(default=True)
    linked_at = models.DateTimeField(auto_now_add=True)
    notes = models.CharField(max_length=200, blank=True)

    class Meta:
        unique_together = ['parent', 'child']
        verbose_name = 'Parent-Child Link'

    def __str__(self):
        return f"{self.parent.user.get_full_name()} → {self.child.user.get_full_name()} ({self.relationship})"


class FamilyMessage(models.Model):
    """Messages sent between parents and the institution."""
    DIRECTION_CHOICES = [('to_school', 'Parent → School'), ('to_parent', 'School → Parent')]
    parent = models.ForeignKey(ParentProfile, on_delete=models.CASCADE, related_name='messages')
    regarding_child = models.ForeignKey(StudentProfile, on_delete=models.SET_NULL, null=True, blank=True)
    direction = models.CharField(max_length=15, choices=DIRECTION_CHOICES, default='to_school')
    subject = models.CharField(max_length=200)
    body = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.subject} ({self.direction})"
