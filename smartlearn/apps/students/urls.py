from django.urls import path
from . import views

app_name = 'students'

urlpatterns = [
    path('dashboard/', views.student_dashboard, name='dashboard'),
    path('list/', views.student_list, name='list'),
    path('<str:student_id>/', views.student_detail, name='detail'),
]
