"""
SmartLearn Live Class Attendance Service
==========================================
Automatically records attendance in the Attendance module
when a student attends a live class for long enough.

Rules:
- Only marks students (not hosts/guests)
- Minimum attendance threshold (default 15 min) must be met
- Creates an AttendanceSession linked to the course + class date
- Creates AttendanceRecord with status='present' for qualifying students
- Students below threshold are marked 'absent'
- Called when: (1) host ends class, (2) class auto-expires
"""
from django.utils import timezone
import logging

logger = logging.getLogger(__name__)


def record_live_class_attendance(live_class):
    """
    Process attendance for all participants of a live class.
    Called when the class ends.

    Args:
        live_class: LiveClass model instance (status must be 'ended')

    Returns:
        dict with counts: present, absent, skipped
    """
    if not live_class.auto_attendance:
        logger.info(f"Auto-attendance disabled for {live_class.title}")
        return {'present': 0, 'absent': 0, 'skipped': 0}

    from apps.attendance.models import AttendanceSession, AttendanceRecord
    from apps.students.models import StudentProfile
    from .models import ClassParticipant

    threshold = live_class.attendance_threshold_minutes
    class_date = (live_class.started_at or live_class.scheduled_at).date()

    # Create or get attendance session for this class
    session, created = AttendanceSession.objects.get_or_create(
        course=live_class.course,
        date=class_date,
        defaults={
            'topic': f"[Live Class] {live_class.title}",
            'created_by': live_class.host,
        }
    )
    if not created:
        # Update topic to reflect it was a live class
        if '[Live Class]' not in (session.topic or ''):
            session.topic = f"[Live Class] {live_class.title}"
            session.save(update_fields=['topic'])

    counts = {'present': 0, 'absent': 0, 'skipped': 0}

    # Get all student participants (exclude host)
    participants = ClassParticipant.objects.filter(
        live_class=live_class,
        role='student',
    ).select_related('user')

    # Get all enrolled students for this course
    enrolled_students = {
        e.student.user_id: e.student
        for e in live_class.course.enrollments.filter(is_active=True).select_related('student')
    }

    # Build participant minutes map: user_id → total minutes
    participant_minutes = {}
    for p in participants:
        uid = p.user_id
        minutes = p.duration_minutes()
        if uid in participant_minutes:
            participant_minutes[uid] += minutes
        else:
            participant_minutes[uid] = minutes

    # Process each enrolled student
    for user_id, student_profile in enrolled_students.items():
        minutes = participant_minutes.get(user_id, 0)

        if minutes >= threshold:
            status = 'present'
            counts['present'] += 1
        elif minutes > 0:
            status = 'late'   # attended but below threshold
            counts['present'] += 1
        else:
            status = 'absent'
            counts['absent'] += 1

        # Create or update attendance record
        AttendanceRecord.objects.update_or_create(
            session=session,
            student=student_profile,
            defaults={
                'status': status,
                'remarks': (
                    f"Auto: Live class '{live_class.title}' — "
                    f"{minutes} min attended"
                    if minutes > 0 else
                    f"Auto: Did not attend live class '{live_class.title}'"
                ),
            }
        )

    # Mark participants as attendance_marked
    ClassParticipant.objects.filter(live_class=live_class).update(
        attendance_marked=True
    )

    logger.info(
        f"Live class attendance recorded for '{live_class.title}': "
        f"{counts['present']} present, {counts['absent']} absent"
    )

    # Send notifications to students who were marked absent
    _notify_absent_students(live_class, enrolled_students, participant_minutes, threshold)

    return counts


def _notify_absent_students(live_class, enrolled_students, participant_minutes, threshold):
    """Notify students who missed the live class."""
    from apps.notifications.models import Notification

    for user_id, student_profile in enrolled_students.items():
        minutes = participant_minutes.get(user_id, 0)
        if minutes < threshold:
            Notification.objects.create(
                user=student_profile.user,
                title=f"📋 Attendance: Missed Live Class",
                message=(
                    f"You were marked absent for the live class "
                    f"'{live_class.title}' ({live_class.course.code}) "
                    f"on {live_class.started_at.strftime('%d %b %Y') if live_class.started_at else 'N/A'}."
                    f"{'You attended for only ' + str(minutes) + ' min (minimum: ' + str(threshold) + ' min).' if minutes > 0 else ''}"
                ),
                notif_type='warning',
                link=f"/live-classes/{live_class.room_id}/",
            )
