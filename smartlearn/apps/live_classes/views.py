from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.http import JsonResponse
from django.views.decorators.http import require_POST

from .models import LiveClass, ClassParticipant, ClassChatMessage, ClassHandRaise
from .attendance_service import record_live_class_attendance
from apps.courses.models import Course
from apps.students.models import StudentProfile
from core.decorators import lecturer_required, verified_required


@verified_required
def class_list(request):
    """All live classes visible to the current user."""
    if request.user.role == 'student':
        try:
            profile = request.user.student_profile
        except StudentProfile.DoesNotExist:
            profile = StudentProfile.objects.create(user=request.user)
        enrolled_ids = profile.enrollments.filter(is_active=True).values_list('course_id', flat=True)
        classes = LiveClass.objects.filter(
            course__in=enrolled_ids
        ).select_related('course', 'host').order_by('-scheduled_at')

    elif request.user.role == 'lecturer':
        try:
            classes = LiveClass.objects.filter(
                host=request.user
            ).select_related('course').order_by('-scheduled_at')
        except Exception:
            classes = LiveClass.objects.none()

    else:
        classes = LiveClass.objects.all().select_related('course', 'host').order_by('-scheduled_at')

    live_now  = classes.filter(status='live')
    upcoming  = classes.filter(status='scheduled')
    past      = classes.filter(status__in=['ended', 'cancelled'])

    return render(request, 'live_classes/list.html', {
        'live_now': live_now,
        'upcoming': upcoming,
        'past': past,
    })


@lecturer_required
def schedule_class(request):
    """Lecturer schedules a new live class."""
    if request.user.role == 'lecturer':
        try:
            courses = Course.objects.filter(lecturer=request.user.lecturer_profile, is_active=True)
        except Exception:
            courses = Course.objects.filter(is_active=True)
    else:
        courses = Course.objects.filter(is_active=True)

    if request.method == 'POST':
        course_id     = request.POST.get('course')
        title         = request.POST.get('title', '').strip()
        description   = request.POST.get('description', '').strip()
        scheduled_at  = request.POST.get('scheduled_at')
        max_p         = int(request.POST.get('max_participants', 100))
        allow_chat    = 'allow_chat' in request.POST
        allow_hand    = 'allow_hand_raise' in request.POST
        auto_att      = 'auto_attendance' in request.POST
        threshold     = int(request.POST.get('attendance_threshold_minutes', 15))

        if not (course_id and title and scheduled_at):
            messages.error(request, "Please fill in all required fields.")
            return render(request, 'live_classes/schedule.html', {'courses': courses})

        course = get_object_or_404(Course, pk=course_id)
        lc = LiveClass.objects.create(
            course=course, host=request.user,
            title=title, description=description,
            scheduled_at=scheduled_at,
            max_participants=max_p,
            allow_chat=allow_chat,
            allow_hand_raise=allow_hand,
            auto_attendance=auto_att,
            attendance_threshold_minutes=threshold,
        )

        # Notify all enrolled students
        from apps.notifications.models import Notification
        for e in course.enrollments.filter(is_active=True).select_related('student__user'):
            Notification.objects.create(
                user=e.student.user,
                title=f"📹 Live Class Scheduled: {lc.course.code}",
                message=(
                    f"{request.user.get_full_name()} scheduled a live class "
                    f"'{title}' for {lc.scheduled_at.strftime('%d %b %Y at %H:%M')}."
                ),
                notif_type='info',
                link=f"/live-classes/{lc.room_id}/",
            )

        messages.success(request, f"✅ Live class '{title}' scheduled!")
        return redirect('live_classes:detail', room_id=lc.room_id)

    return render(request, 'live_classes/schedule.html', {'courses': courses})


@verified_required
def class_detail(request, room_id):
    live_class   = get_object_or_404(LiveClass, room_id=room_id)
    participants = ClassParticipant.objects.filter(
        live_class=live_class, left_at__isnull=True
    ).select_related('user')
    chat_msgs = ClassChatMessage.objects.filter(
        live_class=live_class
    ).select_related('sender').order_by('created_at')
    is_host = live_class.host == request.user

    # Attendance summary (for ended classes)
    att_summary = None
    if live_class.status == 'ended' and is_host:
        all_p = ClassParticipant.objects.filter(
            live_class=live_class, role='student'
        ).select_related('user')
        att_summary = [{
            'name': p.user.get_full_name(),
            'duration': p.duration_minutes(),
            'marked': p.attendance_marked,
            'qualified': p.duration_minutes() >= live_class.attendance_threshold_minutes,
        } for p in all_p]

    return render(request, 'live_classes/detail.html', {
        'live_class': live_class,
        'participants': participants,
        'chat_messages': chat_msgs,
        'is_host': is_host,
        'att_summary': att_summary,
    })


@verified_required
def join_class(request, room_id):
    """Open the live video room."""
    live_class = get_object_or_404(LiveClass, room_id=room_id)

    if live_class.status == 'ended':
        messages.error(request, "This class has already ended.")
        return redirect('live_classes:detail', room_id=room_id)
    if live_class.status == 'cancelled':
        messages.error(request, "This class was cancelled.")
        return redirect('live_classes:list')

    # Participant record created in WebSocket on_join
    chat_msgs = ClassChatMessage.objects.filter(
        live_class=live_class
    ).select_related('sender').order_by('created_at')

    pinned = chat_msgs.filter(is_pinned=True)

    return render(request, 'live_classes/room.html', {
        'live_class': live_class,
        'is_host': live_class.host == request.user,
        'chat_messages': chat_msgs,
        'pinned_messages': pinned,
        'user': request.user,
        'room_id': str(live_class.room_id),
    })


@login_required
@require_POST
def end_class(request, room_id):
    """Host ends the class and triggers auto-attendance."""
    live_class = get_object_or_404(LiveClass, room_id=room_id, host=request.user)

    live_class.status = 'ended'
    live_class.ended_at = timezone.now()
    live_class.save(update_fields=['status', 'ended_at'])

    # Mark all still-in participants as left
    ClassParticipant.objects.filter(
        live_class=live_class, left_at__isnull=True
    ).update(left_at=timezone.now())

    # Auto-attendance
    counts = {'present': 0, 'absent': 0}
    if live_class.auto_attendance:
        counts = record_live_class_attendance(live_class)
        messages.success(
            request,
            f"✅ Class ended. Attendance recorded: "
            f"{counts['present']} present, {counts['absent']} absent."
        )
    else:
        messages.success(request, "Class ended successfully.")

    return redirect('live_classes:detail', room_id=room_id)


@login_required
@require_POST
def cancel_class(request, room_id):
    live_class = get_object_or_404(LiveClass, room_id=room_id, host=request.user)
    if live_class.status != 'scheduled':
        messages.error(request, "Only scheduled classes can be cancelled.")
        return redirect('live_classes:detail', room_id=room_id)
    live_class.status = 'cancelled'
    live_class.save(update_fields=['status'])

    # Notify enrolled students
    from apps.notifications.models import Notification
    for e in live_class.course.enrollments.filter(is_active=True).select_related('student__user'):
        Notification.objects.create(
            user=e.student.user,
            title=f"❌ Live Class Cancelled: {live_class.title}",
            message=f"The live class '{live_class.title}' for {live_class.course.code} has been cancelled.",
            notif_type='danger',
        )

    messages.warning(request, f"Class '{live_class.title}' cancelled.")
    return redirect('live_classes:list')


@verified_required
def chat_history(request, room_id):
    """JSON API: full chat history for a room."""
    live_class = get_object_or_404(LiveClass, room_id=room_id)
    msgs = ClassChatMessage.objects.filter(
        live_class=live_class
    ).select_related('sender').order_by('created_at')
    return JsonResponse({'messages': [{
        'sender': m.sender.get_full_name() or m.sender.username,
        'sender_role': m.sender.role,
        'message': m.message,
        'timestamp': m.created_at.strftime('%H:%M'),
        'is_pinned': m.is_pinned,
    } for m in msgs]})


@verified_required
def attendance_report(request, room_id):
    """Detailed attendance report for a live class (host/admin only)."""
    live_class = get_object_or_404(LiveClass, room_id=room_id)
    if live_class.host != request.user and not request.user.is_staff:
        messages.error(request, "Access denied.")
        return redirect('live_classes:list')

    participants = ClassParticipant.objects.filter(
        live_class=live_class,
        role='student',
    ).select_related('user').order_by('joined_at')

    enrolled = {
        e.student.user_id: e.student
        for e in live_class.course.enrollments.filter(is_active=True).select_related('student__user')
    }

    report = []
    attended_ids = set()
    for p in participants:
        attended_ids.add(p.user_id)
        report.append({
            'name': p.user.get_full_name(),
            'student_id': getattr(getattr(p.user, 'student_profile', None), 'student_id', '—'),
            'joined_at': p.joined_at,
            'left_at': p.left_at,
            'duration': p.duration_minutes(),
            'qualified': p.duration_minutes() >= live_class.attendance_threshold_minutes,
            'marked': p.attendance_marked,
            'status': 'present' if p.duration_minutes() >= live_class.attendance_threshold_minutes else 'late',
        })

    # Students who never joined
    for uid, student in enrolled.items():
        if uid not in attended_ids:
            report.append({
                'name': student.user.get_full_name(),
                'student_id': student.student_id,
                'joined_at': None,
                'left_at': None,
                'duration': 0,
                'qualified': False,
                'marked': False,
                'status': 'absent',
            })

    report.sort(key=lambda x: x['name'])

    return render(request, 'live_classes/attendance_report.html', {
        'live_class': live_class,
        'report': report,
        'threshold': live_class.attendance_threshold_minutes,
        'total_enrolled': len(enrolled),
        'total_present': sum(1 for r in report if r['qualified']),
        'total_absent': sum(1 for r in report if not r['qualified']),
    })
