from django.urls import path
from . import views

app_name = 'attendance'

urlpatterns = [
    path('<str:course_code>/take/', views.take_attendance, name='take'),
    path('<str:course_code>/report/', views.attendance_report, name='report'),
]
