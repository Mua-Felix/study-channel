"""
SmartLearn Role-Based Access Decorators
=========================================
Use these on any view to restrict access by role.

Usage:
    from core.decorators import lecturer_required, student_required

    @lecturer_required
    def my_view(request):
        ...

    @role_required(['lecturer', 'admin'])
    def another_view(request):
        ...
"""
from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages


def role_required(allowed_roles):
    """
    Decorator factory. Restricts view to users with one of the given roles.
    Also enforces is_verified check.

    Args:
        allowed_roles: list of role strings, e.g. ['lecturer', 'admin']
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect(f'/accounts/login/?next={request.path}')

            # Superusers bypass everything
            if request.user.is_superuser or request.user.is_staff:
                return view_func(request, *args, **kwargs)

            # Verification gate
            if not request.user.is_verified:
                return redirect('/accounts/pending/')

            # Role check
            if request.user.role not in allowed_roles:
                messages.error(
                    request,
                    f"Access denied. This section is for "
                    f"{' / '.join(r.title() for r in allowed_roles)} only."
                )
                return redirect(request.user.get_dashboard_url())

            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator


# ── Convenience decorators ────────────────────────────────────────────────────

def admin_required(view_func):
    """Only administrators can access this view."""
    return role_required(['admin'])(view_func)


def lecturer_required(view_func):
    """Only lecturers (and admins) can access this view."""
    return role_required(['lecturer', 'admin'])(view_func)


def student_required(view_func):
    """Only students (and admins) can access this view."""
    return role_required(['student', 'admin'])(view_func)


def parent_required(view_func):
    """Only parents (and admins) can access this view."""
    return role_required(['parent', 'admin'])(view_func)


def verified_required(view_func):
    """
    Any authenticated user, but must be verified by admin.
    Use this instead of @login_required when verification matters.
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect(f'/accounts/login/?next={request.path}')
        if not (request.user.is_verified or request.user.is_superuser):
            return redirect('/accounts/pending/')
        return view_func(request, *args, **kwargs)
    return wrapper
