from django.urls import path
from . import views

app_name = 'examinations'

urlpatterns = [
    path('', views.exam_list, name='list'),
    path('create/', views.create_exam, name='create'),
    path('<str:exam_code>/', views.exam_detail, name='detail'),
]
