from django.urls import path
from . import views

app_name = 'finance'

urlpatterns = [
    path('', views.payment_list, name='payment_list'),
    path('pay/', views.initiate_payment, name='initiate'),
    path('verify/<str:receipt_id>/', views.verify_payment, name='verify'),
    path('payment/<int:pk>/', views.payment_detail, name='payment_detail'),
]
