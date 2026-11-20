from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    list_display = [
        'email', 'full_name', 'role',
        'is_email_verified', 'is_active', 'created_at'
    ]
    list_filter = ['role', 'is_email_verified', 'is_active']
    search_fields = ['email', 'first_name', 'last_name']
    ordering = ['-created_at']

    fieldsets = UserAdmin.fieldsets + (
        ('SmartMatch Profile', {
            'fields': (
                'role', 'phone', 'location', 'linkedin_url',
                'summary', 'profile_photo', 'is_email_verified'
            )
        }),
    )

    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Role & Profile', {
            'fields': ('email', 'role', 'first_name', 'last_name')
        }),
    )