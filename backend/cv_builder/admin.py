from django.contrib import admin
from .models import CVProfile, GeneratedCV


@admin.register(CVProfile)
class CVProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'full_name', 'updated_at']
    search_fields = ['user__email', 'full_name']


@admin.register(GeneratedCV)
class GeneratedCVAdmin(admin.ModelAdmin):
    list_display = ['user', 'template_name', 'file_size_kb', 'created_at']
    list_filter  = ['template_name']