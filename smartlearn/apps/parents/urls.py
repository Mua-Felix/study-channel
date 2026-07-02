from django.urls import path
from . import views

app_name = 'parents'

urlpatterns = [
    path('dashboard/', views.parent_dashboard, name='dashboard'),
    path('family/', views.family_dashboard, name='family_dashboard'),
    path('family/child/<str:student_id>/', views.child_detail, name='child_detail'),
    path('family/add-child/', views.add_child_request, name='add_child'),
    path('family/remove-child/<str:student_id>/', views.remove_child, name='remove_child'),
    path('family/messages/', views.family_messages, name='messages'),
]
