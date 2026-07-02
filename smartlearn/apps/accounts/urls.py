from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    # ── Public auth ──────────────────────────────────────────────────
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('pending/', views.pending_approval_view, name='pending'),
    path('profile/', views.profile_view, name='profile'),

    # ── Admin approval panel ─────────────────────────────────────────
    path('approvals/', views.approval_dashboard, name='approval_dashboard'),
    path('approvals/<int:user_id>/approve/', views.approve_user, name='approve'),
    path('approvals/<int:user_id>/reject/', views.reject_user, name='reject'),
    path('approvals/<int:user_id>/change-role/', views.change_role, name='change_role'),
    path('approvals/<int:user_id>/deactivate/', views.deactivate_user, name='deactivate'),
    path('approvals/create/', views.create_user_admin, name='create_user'),
]
