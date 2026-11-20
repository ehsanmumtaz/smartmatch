from django.db import models
from django.conf import settings


class CVProfile(models.Model):
    """Stores the structured data entered in the CV Builder wizard."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='cv_profile',
    )

    # Step 1 — Personal Info
    full_name    = models.CharField(max_length=200, blank=True, default='')
    email        = models.EmailField(blank=True, default='')
    phone        = models.CharField(max_length=30, blank=True, default='')
    location     = models.CharField(max_length=200, blank=True, default='')
    linkedin_url = models.URLField(blank=True, default='')
    github_url   = models.URLField(blank=True, default='')
    summary      = models.TextField(blank=True, default='')

    # Step 2 — Education (JSON list)
    # [{degree, institution, year_start, year_end, cgpa, city}]
    education = models.JSONField(default=list)

    # Step 3 — Experience (JSON list)
    # [{title, company, city, start_date, end_date, is_current, bullets: [str]}]
    experience = models.JSONField(default=list)

    # Step 4 — Skills (JSON list of strings)
    skills = models.JSONField(default=list)

    # Step 5 — Projects (JSON list)
    # [{name, tech_stack, description, github_url}]
    projects = models.JSONField(default=list)

    # Certifications (optional)
    certifications = models.JSONField(default=list)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'cv_profiles'

    def __str__(self):
        return f"CV of {self.user.email}"


class GeneratedCV(models.Model):
    """Stores each generated PDF file."""

    TEMPLATE_CHOICES = (
        ('classic', 'Classic'),
        ('modern',  'Modern'),
        ('minimal', 'Minimal'),
    )

    user          = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='generated_cvs',
    )
    cv_profile    = models.ForeignKey(
        CVProfile,
        on_delete=models.CASCADE,
        related_name='generated_files',
    )
    template_name = models.CharField(max_length=20, choices=TEMPLATE_CHOICES, default='classic')
    pdf_file      = models.FileField(upload_to='generated_cvs/')
    file_size_kb  = models.IntegerField(null=True, blank=True)
    created_at    = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'generated_cvs'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.email} — {self.template_name} CV"