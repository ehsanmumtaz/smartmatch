from django.contrib import admin
from .models import MatchResult


@admin.register(MatchResult)
class MatchResultAdmin(admin.ModelAdmin):
    list_display = ['user', 'job', 'match_score', 'semantic_score', 'skill_coverage', 'computed_at']
    list_filter = []
    search_fields = ['user__email', 'job__title']
    ordering = ['-match_score']
    readonly_fields = ['computed_at']