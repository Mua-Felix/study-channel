from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from .models import Message, Announcement


@login_required
def inbox(request):
    received = Message.objects.filter(
        recipient=request.user
    ).select_related('sender').order_by('-created_at')

    # Mark all as read
    received.filter(is_read=False).update(is_read=True)

    # Announcements for this user's role
    audience_filters = ['all']
    if hasattr(request.user, 'role'):
        role = request.user.role
        if role == 'student':
            audience_filters.append('students')
        elif role == 'lecturer':
            audience_filters.append('lecturers')
        elif role == 'parent':
            audience_filters.append('parents')

    announcements = Announcement.objects.filter(
        audience__in=audience_filters, is_active=True
    ).order_by('-created_at')

    return render(request, 'communication/inbox.html', {
        'messages_list': received,
        'announcements': announcements,
    })
