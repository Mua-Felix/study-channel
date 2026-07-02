from django.contrib.auth.models import AbstractUser
from django.db import models
from core.constants import USER_ROLES, ROLE_STUDENT


class CustomUser(AbstractUser):
    """
    SmartLearn custom user model.

    AUTHORIZATION FLOW:
    1. Public registration → role is ALWAYS 'student', is_verified=False
    2. Admin creates lecturers/parents directly from admin panel
    3. Admin verifies accounts via the Pending Approvals page
    4. Only verified accounts can access role dashboards
    5. Role cannot be changed by the user — only by admin
    """
    role = models.CharField(
        max_length=20,
        choices=USER_ROLES,
        default=ROLE_STUDENT,
        help_text="Set by admin only. Students register as 'student' and cannot change this."
    )
    phone = models.CharField(
        max_length=20, blank=True,
        help_text="9-digit Cameroonian number e.g. 677123456 (without +237)"
    )
    profile_picture = models.ImageField(
        upload_to='profiles/', blank=True, null=True
    )
    bio = models.TextField(blank=True)
    date_of_birth = models.DateField(null=True, blank=True)

    # ── Verification & Approval ──────────────────────────────────────
    is_verified = models.BooleanField(
        default=False,
        help_text="Admin must verify this account before the user can access their dashboard."
    )
    approved_by = models.ForeignKey(
        'self', null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name='approved_users',
        help_text="Which admin approved this account."
    )
    approved_at = models.DateTimeField(null=True, blank=True)
    rejection_reason = models.CharField(
        max_length=300, blank=True,
        help_text="If account was rejected, state the reason."
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'

    def __str__(self):
        status = "✅" if self.is_verified else "⏳"
        return f"{status} {self.get_full_name() or self.username} ({self.role})"

    # ── Role helpers ────────────────────────────────────────────────
    @property
    def is_admin(self):
        return self.role == 'admin' or self.is_staff

    @property
    def is_student(self):
        return self.role == 'student'

    @property
    def is_lecturer(self):
        return self.role == 'lecturer'

    @property
    def is_parent(self):
        return self.role == 'parent'

    def get_role_display_icon(self):
        icons = {
            'admin': '⚙️',
            'student': '🎓',
            'lecturer': '👨‍🏫',
            'parent': '👪',
        }
        return icons.get(self.role, '👤')

    # ── Dashboard routing ────────────────────────────────────────────
    def get_dashboard_url(self):
        urls = {
            'admin': '/dashboard/admin/',
            'student': '/dashboard/student/',
            'lecturer': '/dashboard/lecturer/',
            'parent': '/dashboard/parent/',
        }
        return urls.get(self.role, '/dashboard/')
