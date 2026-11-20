from django.db import models
from django.conf import settings


class JobListing(models.Model):

    JOB_TYPE_CHOICES = (
        ('full_time',  'Full-Time'),
        ('part_time',  'Part-Time'),
        ('contract',   'Contract'),
        ('internship', 'Internship'),
        ('remote',     'Remote'),
        ('hybrid',     'Hybrid'),
    )

    EXPERIENCE_LEVEL_CHOICES = (
        ('entry',  'Entry-Level'),
        ('mid',    'Mid-Level'),
        ('senior', 'Senior'),
        ('lead',   'Lead / Principal'),
    )

    STATUS_CHOICES = (
        ('active',   'Active'),
        ('paused',   'Paused'),
        ('closed',   'Closed'),
        ('pending',  'Pending Approval'),   # scraped jobs awaiting admin review
        ('rejected', 'Rejected by Admin'),
    )

    SOURCE_CHOICES = (
        ('employer',  'Employer'),
        ('rozee',     'Rozee.pk'),
        ('mustakbil', 'Mustakbil.com'),
        ('kaggle',    'Kaggle Dataset'),
    )

    # Who posted this job (null for scraped/Kaggle)
    employer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='job_listings',
        null=True,
        blank=True,
        db_index=True,
    )

    # Core job information
    title = models.CharField(max_length=200, db_index=True)
    company = models.CharField(max_length=200, blank=True, default='')
    location = models.CharField(max_length=200, blank=True, default='')
    job_type = models.CharField(
        max_length=20,
        choices=JOB_TYPE_CHOICES,
        default='full_time',
        db_index=True,
    )
    experience_level = models.CharField(
        max_length=20,
        choices=EXPERIENCE_LEVEL_CHOICES,
        default='entry',
        db_index=True,
    )
    salary_range = models.CharField(max_length=100, blank=True, null=True)
    description = models.TextField()
    required_skills = models.JSONField(default=list)

    # Status and source
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='active',
        db_index=True,
    )
    source = models.CharField(
        max_length=20,
        choices=SOURCE_CHOICES,
        default='employer',
    )

    # External URL (for scraped jobs)
    external_url = models.URLField(blank=True, null=True)
    external_id = models.CharField(max_length=200, blank=True, null=True, unique=True)

    # SBERT embedding cache
    embedding = models.JSONField(null=True, blank=True)
    embedding_status = models.CharField(
        max_length=20,
        default='pending',
        choices=(
            ('pending',   'Pending'),
            ('computing', 'Computing'),
            ('completed', 'Completed'),
            ('failed',    'Failed'),
        ),
    )

    # Admin fields
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='approved_jobs',
        null=True,
        blank=True,
    )
    approved_at = models.DateTimeField(null=True, blank=True)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'job_listings'
        ordering = ['-created_at']
        verbose_name = 'Job Listing'
        verbose_name_plural = 'Job Listings'
        indexes = [
          models.Index(fields=['status', 'embedding_status'], name='job_status_embed_idx'),
          models.Index(fields=['status', 'created_at'],       name='job_status_created_idx'),
          models.Index(fields=['source', 'status'],           name='job_source_status_idx'),
        ]

    def __str__(self):
        return f"{self.title} at {self.company}"


class Application(models.Model):

    STATUS_CHOICES = (
        ('applied',      'Applied'),
        ('saved',        'Saved'),
        ('shortlisted',  'Shortlisted'),
        ('interviewing', 'Interviewing'),
        ('rejected',     'Rejected'),
        ('offered',      'Offered'),
        ('withdrawn',    'Withdrawn'),
    )

    job = models.ForeignKey(
        JobListing,
        on_delete=models.CASCADE,
        related_name='applications',
        db_index=True,
    )
    applicant = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='applications',
        db_index=True,
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='applied',
        db_index=True,
    )

    # AI match data — stored at application time
    match_score = models.FloatField(null=True, blank=True)
    semantic_score = models.FloatField(null=True, blank=True)
    skill_coverage = models.FloatField(null=True, blank=True)
    weights_used = models.JSONField(null=True, blank=True)
    shap_values = models.JSONField(null=True, blank=True)
    shap_explanation = models.TextField(null=True, blank=True)

    # Timestamps
    applied_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'applications'
        unique_together = ['job', 'applicant']
        ordering = ['-applied_at']

    def __str__(self):
        return f"{self.applicant.email} → {self.job.title}"