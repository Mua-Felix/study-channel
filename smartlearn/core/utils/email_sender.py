"""
SmartLearn Email Utilities
Sends transactional emails for registrations, payments, grade notifications.
Modify TEMPLATES dict below to change email content.
"""
from django.core.mail import send_mail
from django.conf import settings
from django.template.loader import render_to_string


def send_welcome_email(user):
    """Send welcome email to new user after registration."""
    subject = f"Welcome to SmartLearn, {user.first_name}! 🎓"
    message = (
        f"Hello {user.get_full_name()},\n\n"
        f"Welcome to SmartLearn — Cameroon's premier e-learning platform!\n\n"
        f"Your account details:\n"
        f"  Username: {user.username}\n"
        f"  Role: {user.get_role_display()}\n\n"
        f"Visit your dashboard at: http://127.0.0.1:8000/dashboard/\n\n"
        f"Best regards,\nThe SmartLearn Team 🇨🇲"
    )
    try:
        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            fail_silently=True,
        )
    except Exception:
        pass  # Never break user flow on email failure


def send_payment_receipt(payment):
    """Send payment receipt email after successful transaction."""
    subject = f"SmartLearn Payment Receipt — {payment.receipt_id}"
    message = (
        f"Hello {payment.user.get_full_name()},\n\n"
        f"Your payment has been received.\n\n"
        f"Receipt: {payment.receipt_id}\n"
        f"Amount: {payment.amount:,.0f} FCFA\n"
        f"Method: {payment.get_payment_method_display()}\n"
        f"Status: {payment.get_status_display()}\n"
        f"Date: {payment.created_at.strftime('%d %B %Y %H:%M')}\n\n"
        f"Thank you for using SmartLearn!\n\nSmartLearn Finance Team 🇨🇲"
    )
    try:
        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[payment.user.email],
            fail_silently=True,
        )
    except Exception:
        pass


def send_grade_notification(student_user, grade_report):
    """Notify student when a new grade report is published."""
    subject = f"New Grade Report — {grade_report.course.code}"
    message = (
        f"Hello {student_user.get_full_name()},\n\n"
        f"A grade report has been published for {grade_report.course.title}.\n\n"
        f"  Course: {grade_report.course.code}\n"
        f"  Total Score: {grade_report.total_score}/20\n"
        f"  Grade: {grade_report.grade}\n"
        f"  Semester: {grade_report.semester} ({grade_report.academic_year})\n\n"
        f"Login to view your full grade report at: http://127.0.0.1:8000/grading/my/\n\n"
        f"Best regards,\nSmartLearn Academic Team 🇨🇲"
    )
    try:
        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[student_user.email],
            fail_silently=True,
        )
    except Exception:
        pass


def send_exam_reminder(student_user, exam):
    """Remind students 24 hours before an exam."""
    subject = f"Exam Reminder — {exam.title} Tomorrow"
    message = (
        f"Hello {student_user.get_full_name()},\n\n"
        f"This is a reminder that you have an upcoming examination:\n\n"
        f"  Exam: {exam.title}\n"
        f"  Course: {exam.course.code} — {exam.course.title}\n"
        f"  Date: {exam.date.strftime('%d %B %Y at %H:%M')}\n"
        f"  Venue: {exam.venue or 'TBA'}\n"
        f"  Duration: {exam.duration_minutes} minutes\n"
        f"  Pass Mark: {exam.pass_mark}/{exam.total_marks}\n\n"
        f"{'AI Assistant will be DISABLED during this exam.' if exam.ai_disabled else ''}\n\n"
        f"Good luck!\nSmartLearn Academic Team 🇨🇲"
    )
    try:
        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[student_user.email],
            fail_silently=True,
        )
    except Exception:
        pass
