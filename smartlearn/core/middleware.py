"""
SmartLearn Authorization Middleware
====================================
Enforces the verification gate on every request.

Flow:
1. User logs in with username + password ✓
2. Django checks is_active (standard)  ✓
3. This middleware checks is_verified   ← NEW GATE
4. If not verified → redirect to pending page (not dashboard)
5. If verified → normal access

Exempt paths (always accessible even without verification):
- /accounts/login/
- /accounts/logout/
- /accounts/register/
- /accounts/pending/        ← "Your account is pending approval" page
- /accounts/profile/        ← user can fill in their profile while waiting
- /admin/                   ← Django admin (protected by is_staff)
- /static/ and /media/
"""
from django.shortcuts import redirect
from django.urls import reverse

# Paths that bypass the verification check
EXEMPT_PATHS = [
    '/accounts/login/',
    '/accounts/logout/',
    '/accounts/register/',
    '/accounts/pending/',
    '/accounts/profile/',
    '/admin/',
    '/static/',
    '/media/',
    '/i18n/',
    '/fr/accounts/',
]


class VerificationMiddleware:
    """
    Redirects unverified users to the pending-approval page.
    Superusers and staff are always exempt.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.user.is_authenticated:
            # Superusers / staff are never blocked
            if not (request.user.is_superuser or request.user.is_staff):
                # Check if path is exempt
                path = request.path
                is_exempt = any(path.startswith(p) for p in EXEMPT_PATHS)

                if not is_exempt and not request.user.is_verified:
                    return redirect('/accounts/pending/')

        return self.get_response(request)


class RoleAccessMiddleware:
    """
    Prevents users from accessing dashboards/features
    that don't belong to their role.

    Examples:
    - Student visiting /dashboard/lecturer/ → blocked
    - Parent visiting /marks/ (lecturer feature) → blocked
    - Lecturer visiting /parents/family/ → blocked
    """

    ROLE_RESTRICTIONS = {
        # path_prefix → allowed roles
        '/dashboard/admin/':    ['admin'],
        '/dashboard/lecturer/': ['lecturer', 'admin'],
        '/dashboard/student/':  ['student', 'admin'],
        '/dashboard/parent/':   ['parent', 'admin'],
        '/parents/family/':     ['parent', 'admin'],
        '/parents/':            ['parent', 'admin'],
        '/marks/':              ['lecturer', 'admin'],
        '/live-classes/schedule/': ['lecturer', 'admin'],
        '/analytics/':          ['admin'],
        '/students/list/':      ['lecturer', 'admin'],
        '/lecturers/list/':     ['student', 'lecturer', 'admin', 'parent'],
    }

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.user.is_authenticated and request.user.is_verified:
            path = request.path
            role = getattr(request.user, 'role', '')

            # Superusers bypass all restrictions
            if request.user.is_superuser:
                return self.get_response(request)

            for prefix, allowed_roles in self.ROLE_RESTRICTIONS.items():
                if path.startswith(prefix):
                    if role not in allowed_roles:
                        # Redirect to their own dashboard with an error
                        return redirect(
                            request.user.get_dashboard_url() +
                            '?access_denied=1'
                        )
                    break

        return self.get_response(request)
