from django.urls import path
from . import views

app_name = 'marks'

urlpatterns = [
    path('', views.marks_dashboard, name='dashboard'),
    path('my/', views.my_marks, name='my_marks'),
    path('<str:course_code>/enter/', views.enter_marks, name='enter'),
    path('<str:course_code>/upload/', views.upload_marks, name='upload'),
    path('<str:course_code>/template/', views.download_template, name='template'),
    path('<str:course_code>/view/', views.course_marks, name='course_marks'),
    path('<str:course_code>/export/', views.export_marks_excel, name='export'),
]
