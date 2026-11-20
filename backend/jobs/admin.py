from django.contrib import admin
from .models import JobListing, Application


@admin.register(JobListing)
class JobListingAdmin(admin.ModelAdmin):
    list_display = [
        'title', 'company', 'employer', 'job_type',
        'experience_level', 'status', 'source', 'created_at'
    ]
    list_filter = ['status', 'job_type', 'experience_level', 'source']
    search_fields = ['title', 'company', 'description']
    ordering = ['-created_at']
    readonly_fields = ['embedding_status', 'created_at', 'updated_at']


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = [
        'applicant', 'job', 'status',
        'match_score', 'applied_at'
    ]
    list_filter = ['status']
    search_fields = ['applicant__email', 'job__title']
    ordering = ['-applied_at']