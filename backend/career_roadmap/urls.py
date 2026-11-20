from django.urls import path
from . import views
from . import admin_views

urlpatterns = [
    # existing
    path('roles/',              views.list_roles,      name='roadmap-roles'),
    path('roles/<int:pk>/gap/', views.role_skill_gap,  name='roadmap-gap'),
    path('progress/',           views.update_progress, name='roadmap-progress'),
    path('my-progress/',        views.my_progress,     name='roadmap-my-progress'),

    # admin taxonomy editor
    path('admin/roles/',                     admin_views.admin_roles,       name='admin-roles'),
    path('admin/roles/<int:pk>/',            admin_views.admin_role_detail, name='admin-role-detail'),
    path('admin/roles/<int:pk>/skills/',     admin_views.admin_add_skill,   name='admin-role-add-skill'),
    path('admin/skills/<int:pk>/',           admin_views.admin_skill_detail,name='admin-skill-detail'),
    path('admin/thresholds/', admin_views.admin_thresholds, name='admin-thresholds'),
]