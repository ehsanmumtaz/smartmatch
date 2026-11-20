from django.db import models
from users.models import CustomUser
from jobs.models import JobListing

class Conversation(models.Model):
    seeker   = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='seeker_conversations')
    employer = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='employer_conversations')
    job      = models.ForeignKey(JobListing, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('seeker', 'employer', 'job')
        indexes = [models.Index(fields=['seeker', 'employer'])]

    def unread_count(self, user):
        return self.messages.filter(is_read=False).exclude(sender=user).count()

class Message(models.Model):
    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name='messages')
    sender       = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    content      = models.TextField()
    is_read      = models.BooleanField(default=False)
    created_at   = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']
        indexes  = [models.Index(fields=['conversation', 'created_at'])]