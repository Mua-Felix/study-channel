from django.urls import path
from . import views

app_name = 'courses'

urlpatterns = [
    path('', views.course_list, name='list'),
    path('my/', views.my_courses, name='my_courses'),
    path('<str:code>/', views.course_detail, name='detail'),
    path('<str:code>/enroll/', views.enroll_course, name='enroll'),
]
