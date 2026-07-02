from django.urls import path
from . import views

app_name = 'lecturers'

urlpatterns = [
    path('dashboard/', views.lecturer_dashboard, name='dashboard'),
    path('list/', views.lecturer_list, name='list'),
    path('<str:lecturer_id>/', views.lecturer_detail, name='detail'),
]
