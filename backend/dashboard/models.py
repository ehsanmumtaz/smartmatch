from django.db import models
from django.conf import settings


class Notification(models.Model):
    """In-app notifications for users"""

    TYPE_CHOICES = (
        ('resume_processed',    'Resume Processed'),
        ('new_match',           'New Job Match'),
        ('application_received','Application Received'),
        ('status_changed',      'Application Status Changed'),
        ('job_approved',        'Job Approved'),
        ('job_rejected',        'Job Rejected'),
        ('system',              'System Notice'),
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notifications',
        db_index=True,
    )
    notification_type = models.CharField(
        max_length=30,
        choices=TYPE_CHOICES,
        db_index=True,
    )
    title = models.CharField(max_length=200)
    message = models.TextField()
    is_read = models.BooleanField(default=False, db_index=True)

    # Optional link
    action_url = models.CharField(max_length=200, blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        db_table = 'notifications'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.email} — {self.title}"