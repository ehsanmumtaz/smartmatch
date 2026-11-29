from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from . import views

urlpatterns = [

    # ── Registration ──────────────────────────────────────
    path('register/', views.register_view, name='auth-register'),

    # ── Email Verification ────────────────────────────────
    path('verify-email/', views.verify_email_view, name='auth-verify-email'),
    path('resend-verification/', views.resend_verification_view, name='auth-resend-verification'),

    # ── Login / Logout ────────────────────────────────────
    path('login/', views.login_view, name='auth-login'),
    path('logout/', views.logout_view, name='auth-logout'),

    # ── Token Management ──────────────────────────────────
    # TokenRefreshView is provided by SimpleJWT
    path('token/refresh/', TokenRefreshView.as_view(), name='auth-token-refresh'),

    # ── Current User ──────────────────────────────────────
    path('me/', views.me_view, name='auth-me'),

    # ── Profile Management ────────────────────────────────
    path('profile/update/', views.update_profile_view, name='auth-profile-update'),
    path('change-password/', views.change_password_view, name='auth-change-password'),

    # ── Password Reset ────────────────────────────────────
    path('password-reset/', views.password_reset_request_view, name='auth-password-reset'),
    path('password-reset-confirm/', views.password_reset_confirm_view, name='auth-password-reset-confirm'),
    
    path('admin/users/', views.admin_users_list, name='admin-users-list'),
    path('admin/users/<int:pk>/', views.admin_set_user_active, name='admin-user-active'),
]