from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.dashboard_router, name='router'),
    path('admin/', views.admin_dashboard, name='admin'),
    path('student/', views.student_dashboard, name='student'),
    path('lecturer/', views.lecturer_dashboard, name='lecturer'),
    path('parent/', views.parent_dashboard, name='parent'),
]
