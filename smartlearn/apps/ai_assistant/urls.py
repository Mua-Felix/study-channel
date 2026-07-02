from django.urls import path
from . import views

app_name = 'ai'

urlpatterns = [
    path('', views.ai_home, name='home'),
    path('start/', views.start_conversation, name='start'),
    path('chat/<int:conv_id>/', views.chat_view, name='chat'),
    path('chat/<int:conv_id>/send/', views.send_message, name='send_message'),
    path('quiz/generate/', views.generate_quiz_view, name='generate_quiz'),
    path('progress/', views.progress_insights, name='progress'),
]
