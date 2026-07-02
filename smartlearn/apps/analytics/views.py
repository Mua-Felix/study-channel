from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum
from apps.accounts.models import CustomUser
from apps.courses.models import Course, Enrollment
from apps.students.models import StudentProfile
from apps.finance.models import Payment


@login_required
def analytics_dashboard(request):
    if not (request.user.role == 'admin' or request.user.is_staff):
        messages.error(request, "Access denied. Admins only.")
        return redirect('/dashboard/')

    revenue_result = Payment.objects.filter(
        status='completed'
    ).aggregate(total=Sum('amount'))
    revenue = revenue_result['total'] or 0

    context = {
        'total_users': CustomUser.objects.count(),
        'total_students': StudentProfile.objects.count(),
        'total_courses': Course.objects.filter(is_active=True).count(),
        'total_enrollments': Enrollment.objects.count(),
        'total_payments': Payment.objects.filter(status='completed').count(),
        'revenue': revenue,
    }
    return render(request, 'analytics/dashboard.html', context)
