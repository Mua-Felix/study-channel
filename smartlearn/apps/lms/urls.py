from django.urls import path
from . import views

app_name = 'lms'

urlpatterns = [
    path('<str:course_code>/materials/', views.course_materials, name='materials'),
    path('material/<int:pk>/', views.material_detail, name='material_detail'),
    path('<str:course_code>/quizzes/', views.quiz_list, name='quiz_list'),
    path('quiz/<int:quiz_id>/take/', views.take_quiz, name='take_quiz'),
    path('quiz/result/<int:pk>/', views.quiz_result, name='quiz_result'),
]
