from django.db import models
from django.conf import settings


class ResumeProfile(models.Model):

    PROCESSING_STATUS_CHOICES = (
        ('none',       'No Resume'),
        ('pending',    'Pending'),
        ('processing', 'Processing'),
        ('completed',  'Completed'),
        ('failed',     'Failed'),
    )

    EXPERIENCE_LEVEL_CHOICES = (
        ('junior', 'Junior (0-2 years)'),
        ('mid',    'Mid (2-5 years)'),
        ('senior', 'Senior (5+ years)'),
        ('unknown', 'Unknown'),
    )

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='resume_profile',
    )

    # File storage
    resume_file = models.FileField(
        upload_to='resumes/',
        null=True,
        blank=True,
    )
    original_filename = models.CharField(max_length=255, blank=True, null=True)
    file_size_kb = models.IntegerField(null=True, blank=True)

    # Extracted text by section
    raw_text = models.TextField(blank=True, null=True)
    skills_text = models.TextField(blank=True, null=True)
    experience_text = models.TextField(blank=True, null=True)
    education_text = models.TextField(blank=True, null=True)
    projects_text = models.TextField(blank=True, null=True)
    summary_text = models.TextField(blank=True, null=True)

    # Inferred metadata
    experience_level = models.CharField(
        max_length=20,
        choices=EXPERIENCE_LEVEL_CHOICES,
        default='unknown',
    )
    education_degree = models.CharField(max_length=100, blank=True, null=True)
    total_years_experience = models.FloatField(null=True, blank=True)

    # Processing state
    processing_status = models.CharField(
        max_length=20,
        choices=PROCESSING_STATUS_CHOICES,
        default='none',
        db_index=True,
    )
    celery_task_id = models.CharField(max_length=255, blank=True, null=True)
    error_message = models.TextField(blank=True, null=True)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'resume_profiles'

    def __str__(self):
        return f"Resume of {self.user.email} ({self.processing_status})"


class ExtractedSkill(models.Model):

    SOURCE_SECTION_CHOICES = (
        ('skills',     'Skills Section'),
        ('experience', 'Experience Section'),
        ('projects',   'Projects Section'),
        ('education',  'Education Section'),
        ('general',    'General'),
    )

    resume_profile = models.ForeignKey(
        ResumeProfile,
        on_delete=models.CASCADE,
        related_name='skills',
    )
    skill_name = models.CharField(max_length=100)
    canonical_name = models.CharField(max_length=100, db_index=True)
    confidence = models.FloatField(default=1.0)
    source_section = models.CharField(
        max_length=20,
        choices=SOURCE_SECTION_CHOICES,
        default='skills',
    )

    class Meta:
        db_table = 'extracted_skills'
        unique_together = ['resume_profile', 'canonical_name']
        ordering = ['-confidence']

    def __str__(self):
        return f"{self.canonical_name} ({self.resume_profile.user.email})"