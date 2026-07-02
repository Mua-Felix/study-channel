def global_context(request):
    """
    Injects globally useful variables into every template.
    Registered in settings.py TEMPLATES > context_processors.
    Safe — never raises exceptions.
    """
    context = {}

    if not request.user.is_authenticated:
        return context

    try:
        from apps.notifications.models import Notification
        context['unread_notifications'] = Notification.objects.filter(
            user=request.user, is_read=False
        ).count()
    except Exception:
        context['unread_notifications'] = 0

    # Pending approvals count for admin badge
    if getattr(request.user, 'role', '') == 'admin' or request.user.is_staff:
        try:
            from apps.accounts.models import CustomUser
            context['pending_approvals_count'] = CustomUser.objects.filter(
                is_verified=False, is_superuser=False, is_active=True
            ).count()
        except Exception:
            context['pending_approvals_count'] = 0

    try:
        from apps.communication.models import Announcement
        audience_filters = ['all']
        role = getattr(request.user, 'role', '')
        if role == 'student':
            audience_filters.append('students')
        elif role == 'lecturer':
            audience_filters.append('lecturers')
        elif role == 'parent':
            audience_filters.append('parents')

        context['site_announcements'] = Announcement.objects.filter(
            audience__in=audience_filters, is_active=True
        ).order_by('-created_at')[:3]
    except Exception:
        context['site_announcements'] = []

    return context
