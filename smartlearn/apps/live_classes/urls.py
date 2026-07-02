from django.urls import path
from . import views

app_name = 'live_classes'

urlpatterns = [
    path('', views.class_list, name='list'),
    path('schedule/', views.schedule_class, name='schedule'),
    path('<uuid:room_id>/', views.class_detail, name='detail'),
    path('<uuid:room_id>/join/', views.join_class, name='join'),
    path('<uuid:room_id>/end/', views.end_class, name='end'),
    path('<uuid:room_id>/cancel/', views.cancel_class, name='cancel'),
    path('<uuid:room_id>/chat/', views.chat_history, name='chat_history'),
    path('<uuid:room_id>/attendance/', views.attendance_report, name='attendance_report'),
]
