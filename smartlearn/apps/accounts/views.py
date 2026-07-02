from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone

from .forms import RegisterForm, LoginForm, ProfileUpdateForm, AdminCreateUserForm
from .models import CustomUser
from core.decorators import admin_required


# ── Public Auth Views ─────────────────────────────────────────────────────────

def register_view(request):
    """
    Public registration — always creates a STUDENT account.
    Account is inactive (is_verified=False) until admin approves.
    """
    if request.user.is_authenticated:
        return redirect(request.user.get_dashboard_url())

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.info(
                request,
                f"Welcome, {user.first_name}! Your account has been created as a Student. "
                f"Please wait for admin approval before accessing your dashboard."
            )
            return redirect('/accounts/pending/')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field.replace('_',' ').title()}: {error}")
    else:
        form = RegisterForm()

    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        if not request.user.is_verified and not request.user.is_staff:
            return redirect('/accounts/pending/')
        return redirect(request.user.get_dashboard_url())

    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)

            # Gate: check verification immediately after login
            if not user.is_verified and not user.is_staff and not user.is_superuser:
                messages.warning(
                    request,
                    "Your account is pending admin approval. "
                    "You will receive a notification once it is approved."
                )
                return redirect('/accounts/pending/')

            messages.success(request, f"Welcome back, {user.first_name or user.username}!")
            next_url = request.GET.get('next', user.get_dashboard_url())
            return redirect(next_url)
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = LoginForm()

    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out successfully.")
    return redirect('/accounts/login/')


def pending_approval_view(request):
    """
    Shown to users who have registered but are not yet verified by admin.
    They can see their status and profile here.
    """
    if not request.user.is_authenticated:
        return redirect('/accounts/login/')

    # Already verified — send to dashboard
    if request.user.is_verified or request.user.is_staff:
        return redirect(request.user.get_dashboard_url())

    return render(request, 'accounts/pending.html', {'user': request.user})


@login_required
def profile_view(request):
    user = request.user
    if request.method == 'POST':
        user.first_name = request.POST.get('first_name', user.first_name).strip()
        user.last_name = request.POST.get('last_name', user.last_name).strip()
        user.email = request.POST.get('email', user.email).strip()
        user.phone = request.POST.get('phone', user.phone).strip()
        user.bio = request.POST.get('bio', user.bio).strip()
        dob = request.POST.get('date_of_birth', '').strip()
        if dob:
            try:
                from datetime import date
                year, month, day = dob.split('-')
                user.date_of_birth = date(int(year), int(month), int(day))
            except (ValueError, AttributeError):
                pass
        if request.FILES.get('profile_picture'):
            user.profile_picture = request.FILES['profile_picture']
        user.save()
        messages.success(request, "Profile updated successfully!")
        return redirect('accounts:profile')
    return render(request, 'accounts/profile.html')


# ── Admin Approval Panel ──────────────────────────────────────────────────────

@admin_required
def approval_dashboard(request):
    """
    Admin panel for managing user approvals, role assignments, and account creation.
    Only accessible to admin role users.
    """
    pending = CustomUser.objects.filter(
        is_verified=False, is_superuser=False
    ).order_by('date_joined')

    verified = CustomUser.objects.filter(
        is_verified=True, is_superuser=False
    ).order_by('role', 'first_name')

    stats = {
        'total': CustomUser.objects.filter(is_superuser=False).count(),
        'pending': pending.count(),
        'students': verified.filter(role='student').count(),
        'lecturers': verified.filter(role='lecturer').count(),
        'parents': verified.filter(role='parent').count(),
    }

    return render(request, 'accounts/approval_dashboard.html', {
        'pending': pending,
        'verified': verified,
        'stats': stats,
    })


@admin_required
def approve_user(request, user_id):
    """Approve a pending user and set their role."""
    user = get_object_or_404(CustomUser, pk=user_id, is_superuser=False)

    if request.method == 'POST':
        role = request.POST.get('role', 'student')
        user.role = role
        user.is_verified = True
        user.approved_by = request.user
        user.approved_at = timezone.now()
        user.rejection_reason = ''
        user.save()

        # Auto-create the role profile
        _create_role_profile(user)

        # Notify the user
        from apps.notifications.models import Notification
        Notification.objects.create(
            user=user,
            title="✅ Account Approved!",
            message=(
                f"Your SmartLearn account has been approved as a "
                f"{user.get_role_display()}. You can now access your dashboard."
            ),
            notif_type='success',
            link=user.get_dashboard_url(),
        )

        messages.success(
            request,
            f"✅ {user.get_full_name()} approved as {user.get_role_display()}."
        )

    return redirect('accounts:approval_dashboard')


@admin_required
def reject_user(request, user_id):
    """Reject a pending user with a reason."""
    user = get_object_or_404(CustomUser, pk=user_id, is_superuser=False)

    if request.method == 'POST':
        reason = request.POST.get('reason', 'Account rejected by administrator.').strip()
        user.is_verified = False
        user.is_active = False   # disable login entirely after rejection
        user.rejection_reason = reason
        user.save()

        from apps.notifications.models import Notification
        Notification.objects.create(
            user=user,
            title="❌ Account Not Approved",
            message=f"Your account was not approved. Reason: {reason}",
            notif_type='danger',
        )
        messages.warning(request, f"Account for {user.get_full_name()} has been rejected.")

    return redirect('accounts:approval_dashboard')


@admin_required
def change_role(request, user_id):
    """Admin changes an already-verified user's role."""
    user = get_object_or_404(CustomUser, pk=user_id, is_superuser=False)

    if request.method == 'POST':
        new_role = request.POST.get('role', user.role)
        old_role = user.role
        user.role = new_role
        user.save()
        _create_role_profile(user)

        from apps.notifications.models import Notification
        Notification.objects.create(
            user=user,
            title="🔄 Account Role Updated",
            message=(
                f"Your account role has been changed from "
                f"{old_role.title()} to {new_role.title()} by the administrator."
            ),
            notif_type='info',
            link=user.get_dashboard_url(),
        )
        messages.success(
            request,
            f"Role for {user.get_full_name()} changed from {old_role} → {new_role}."
        )

    return redirect('accounts:approval_dashboard')


@admin_required
def create_user_admin(request):
    """
    Admin creates a new user (lecturer or parent) directly.
    These accounts are pre-verified and ready to use immediately.
    """
    if request.method == 'POST':
        form = AdminCreateUserForm(request.POST)
        if form.is_valid():
            user = form.save()
            user.approved_by = request.user
            user.approved_at = timezone.now()
            user.save()
            _create_role_profile(user)

            from apps.notifications.models import Notification
            Notification.objects.create(
                user=user,
                title="🎉 Welcome to SmartLearn!",
                message=(
                    f"Your {user.get_role_display()} account has been created by the administrator. "
                    f"You can now login and access your dashboard."
                ),
                notif_type='success',
                link=user.get_dashboard_url(),
            )
            messages.success(
                request,
                f"✅ {user.get_role_display()} account created for {user.get_full_name()}."
            )
            return redirect('accounts:approval_dashboard')
        else:
            for field, errs in form.errors.items():
                for e in errs:
                    messages.error(request, f"{field}: {e}")
    else:
        form = AdminCreateUserForm()

    return render(request, 'accounts/create_user.html', {'form': form})


@admin_required
def deactivate_user(request, user_id):
    """Admin disables a user account."""
    user = get_object_or_404(CustomUser, pk=user_id, is_superuser=False)
    if request.method == 'POST':
        user.is_active = False
        user.is_verified = False
        user.save()
        messages.success(request, f"{user.get_full_name()} account deactivated.")
    return redirect('accounts:approval_dashboard')


# ── Helpers ───────────────────────────────────────────────────────────────────

def _create_role_profile(user):
    """Create the matching profile model for a given user role."""
    if user.role == 'student':
        from apps.students.models import StudentProfile
        StudentProfile.objects.get_or_create(user=user)
    elif user.role == 'lecturer':
        from apps.lecturers.models import LecturerProfile
        LecturerProfile.objects.get_or_create(user=user)
    elif user.role == 'parent':
        from apps.parents.models import ParentProfile
        ParentProfile.objects.get_or_create(user=user)
