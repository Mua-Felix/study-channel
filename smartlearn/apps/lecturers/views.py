from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import LecturerProfile
from apps.courses.models import Course


@login_required
def lecturer_dashboard(request):
    return redirect('dashboard:lecturer')


@login_required
def lecturer_list(request):
    lecturers = LecturerProfile.objects.filter(
        is_active=True
    ).select_related('user').order_by('lecturer_id')
    return render(request, 'lecturers/list.html', {'lecturers': lecturers})


@login_required
def lecturer_detail(request, lecturer_id):
    profile = get_object_or_404(LecturerProfile, lecturer_id=lecturer_id)
    courses = Course.objects.filter(
        lecturer=profile, is_active=True
    ).prefetch_related('enrollments')
    return render(request, 'lecturers/detail.html', {
        'profile': profile,
        'courses': courses,
    })
