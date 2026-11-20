from django.urls import path
from . import views

urlpatterns = [

    # ── Seeker Dashboard ──────────────────────────────────────
    path('seeker/',       views.seeker_dashboard,   name='seeker-dashboard'),
    path('seeker/stats/', views.seeker_stats,        name='seeker-stats'),

    # ── Employer Dashboard ────────────────────────────────────
    path('employer/',       views.employer_dashboard, name='employer-dashboard'),
    path('employer/stats/', views.employer_stats,     name='employer-stats'),

    # ── Applications ──────────────────────────────────────────
    path('applications/', views.seeker_applications, name='seeker-applications'),

    # ── Notifications ─────────────────────────────────────────
    path('notifications/',
         views.get_notifications,          name='notifications-list'),
    path('notifications/read-all/',
         views.mark_all_notifications_read, name='notifications-read-all'),
    path('notifications/<int:pk>/read/',
         views.mark_notification_read,      name='notification-read'),
    path('notifications/<int:pk>/',
         views.delete_notification,         name='notification-delete'),
     path('admin/system-stats/', views.admin_system_stats, name='admin-system-stats'),
     path('notifications/read-all/', views.mark_all_notifications_read, name='notifications-read-all'),
     path('admin/system-stats/', views.admin_system_stats, name='admin-system-stats'),
]