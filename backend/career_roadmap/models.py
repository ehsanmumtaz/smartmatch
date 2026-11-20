from django.db import models
from django.conf import settings


class ITRole(models.Model):
    CATEGORY_CHOICES = (
        ('development', 'Software Development'),
        ('data',        'Data & AI'),
        ('devops',      'DevOps & Cloud'),
        ('mobile',      'Mobile Development'),
        ('security',    'Security'),
        ('design',      'Design & UX'),
        ('management',  'Management'),
    )

    name          = models.CharField(max_length=100, unique=True)
    slug          = models.SlugField(max_length=100, unique=True)
    description   = models.TextField(blank=True)
    category      = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    icon          = models.CharField(max_length=50, blank=True)
    roadmap_url   = models.URLField(blank=True, null=True)
    is_active     = models.BooleanField(default=True)
    display_order = models.IntegerField(default=0)

    # Ordered roadmap narrative
    roadmap_overview = models.TextField(blank=True, default='')
    # JSON: [{phase: 1, name: "Foundations", weeks: "1-4", goal: "...", projects: [...]}]
    roadmap_phases   = models.JSONField(default=list)

    class Meta:
        db_table  = 'it_roles'
        ordering  = ['display_order', 'name']

    def __str__(self):
        return self.name


class RoleSkill(models.Model):
    SKILL_LEVEL_CHOICES = (
        ('core',      'Core — Must Have'),
        ('important', 'Important — Should Have'),
        ('useful',    'Useful — Nice to Have'),
    )

    role           = models.ForeignKey(ITRole, on_delete=models.CASCADE, related_name='required_skills')
    skill_name     = models.CharField(max_length=100)
    canonical_name = models.CharField(max_length=100)
    skill_level    = models.CharField(max_length=20, choices=SKILL_LEVEL_CHOICES, default='important')

    # Scoring
    importance_score = models.FloatField(default=0.5)
    tfidf_score      = models.FloatField(default=0.5)
    semantic_score   = models.FloatField(default=0.5)

    # ── NEW FIELDS ────────────────────────────
    # Learning phase (1=Foundation, 2=Core, 3=Advanced)
    learning_phase   = models.IntegerField(default=2)
    phase_name       = models.CharField(max_length=100, blank=True, default='Core Skills')
    # Estimated hours to learn this skill from scratch
    estimated_hours  = models.FloatField(default=15.0)
    # What to search for when looking for tutorials
    search_terms     = models.JSONField(default=list)
    # Rich skill detail: concepts, tools, projects, books, tips
    skill_detail     = models.JSONField(default=dict)
    # ─────────────────────────────────────────

    display_order    = models.IntegerField(default=0)

    class Meta:
        db_table       = 'role_skills'
        unique_together = ['role', 'canonical_name']
        ordering       = ['learning_phase', '-importance_score']

    def __str__(self):
        return f"{self.role.name} -> {self.skill_name}"


class LearningResource(models.Model):
    PLATFORM_CHOICES = (
        ('youtube',  'YouTube'),
        ('coursera', 'Coursera'),
        ('udemy',    'Udemy'),
        ('edx',      'edX'),
        ('docs',     'Official Docs'),
        ('github',   'GitHub'),
        ('book',     'Book / Article'),
        ('other',    'Other'),
    )

    role_skill         = models.ForeignKey(RoleSkill, on_delete=models.CASCADE, related_name='resources')
    title              = models.CharField(max_length=300)
    platform           = models.CharField(max_length=20, choices=PLATFORM_CHOICES)
    url                = models.URLField()
    duration_estimate  = models.CharField(max_length=50, blank=True)
    is_free            = models.BooleanField(default=True)

    # ── NEW FIELDS ────────────────────────────
    rating             = models.FloatField(null=True, blank=True)      # e.g. 4.7
    price_usd          = models.CharField(max_length=20, blank=True)   # e.g. "$15-20"
    instructor         = models.CharField(max_length=200, blank=True)  # e.g. "Dr. Angela Yu"
    # ─────────────────────────────────────────

    display_order      = models.IntegerField(default=0)

    class Meta:
        db_table = 'learning_resources'
        ordering = ['is_free', 'display_order']  # free first

    def __str__(self):
        return f"{self.title} ({self.platform})"


class UserRoadmap(models.Model):
    user       = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='roadmaps')
    role       = models.ForeignKey(ITRole, on_delete=models.CASCADE)
    is_active  = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table       = 'user_roadmaps'
        unique_together = ['user', 'role']

    def __str__(self):
        return f"{self.user.email} -> {self.role.name}"


class SkillProgress(models.Model):
    STATUS_CHOICES = (
        ('not_started', 'Not Started'),
        ('learning',    'Currently Learning'),
        ('learned',     'Learned'),
    )

    user_roadmap   = models.ForeignKey(UserRoadmap, on_delete=models.CASCADE, related_name='skill_progresses')
    role_skill     = models.ForeignKey(RoleSkill, on_delete=models.CASCADE, related_name='user_progresses')
    status         = models.CharField(max_length=20, choices=STATUS_CHOICES, default='not_started')
    coverage_score = models.FloatField(default=0.0)
    priority_score = models.FloatField(default=0.0)
    updated_at     = models.DateTimeField(auto_now=True)

    class Meta:
        db_table       = 'skill_progress'
        unique_together = ['user_roadmap', 'role_skill']

    def __str__(self):
        return f"{self.user_roadmap.user.email} - {self.role_skill.skill_name}: {self.status}"