from django.urls import path
from . import views

app_name = 'grading'

urlpatterns = [
    path('', views.grade_overview, name='overview'),
    path('my/', views.my_grades, name='my_grades'),
]
