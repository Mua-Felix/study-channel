from django.urls import path
from . import views

app_name = 'subscriptions'

urlpatterns = [
    path('', views.plan_list, name='plans'),
    path('subscribe/<str:plan_name>/', views.subscribe, name='subscribe'),
]
