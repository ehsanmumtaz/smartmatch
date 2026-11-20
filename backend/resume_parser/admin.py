from django.contrib import admin
from .models import ResumeProfile, ExtractedSkill


@admin.register(ResumeProfile)
class ResumeProfileAdmin(admin.ModelAdmin):
    list_display = [
        'user', 'experience_level', 'education_degree',
        'processing_status', 'updated_at'
    ]
    list_filter = ['processing_status', 'experience_level']
    search_fields = ['user__email']
    readonly_fields = ['celery_task_id', 'created_at', 'updated_at']


@admin.register(ExtractedSkill)
class ExtractedSkillAdmin(admin.ModelAdmin):
    list_display = ['canonical_name', 'resume_profile', 'confidence', 'source_section']
    list_filter = ['source_section']
    search_fields = ['canonical_name', 'skill_name', 'resume_profile__user__email']