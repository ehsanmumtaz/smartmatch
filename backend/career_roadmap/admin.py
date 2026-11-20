from django.contrib import admin
from .models import ITRole, RoleSkill, LearningResource, UserRoadmap, SkillProgress


@admin.register(ITRole)
class ITRoleAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'is_active', 'display_order']
    list_filter = ['category', 'is_active']
    search_fields = ['name']
    prepopulated_fields = {'slug': ('name',)}


@admin.register(RoleSkill)
class RoleSkillAdmin(admin.ModelAdmin):
    list_display = ['skill_name', 'role', 'skill_level', 'importance_score']
    list_filter = ['role', 'skill_level']
    search_fields = ['skill_name', 'role__name']


@admin.register(LearningResource)
class LearningResourceAdmin(admin.ModelAdmin):
    list_display = ['title', 'platform', 'is_free', 'role_skill']
    list_filter = ['platform', 'is_free']


@admin.register(UserRoadmap)
class UserRoadmapAdmin(admin.ModelAdmin):
    list_display = ['user', 'role', 'is_active', 'created_at']


@admin.register(SkillProgress)
class SkillProgressAdmin(admin.ModelAdmin):
    list_display = ['user_roadmap', 'role_skill', 'status', 'coverage_score']
    list_filter = ['status']