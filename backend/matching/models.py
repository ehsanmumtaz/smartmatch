from django.db import models
from django.conf import settings


class MatchResult(models.Model):
    """
    Cached match results for a user-job pair.
    Recomputed when resume is updated or job changes.
    """

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='match_results',
        db_index=True,
    )
    job = models.ForeignKey(
        'jobs.JobListing',
        on_delete=models.CASCADE,
        related_name='match_results',
        db_index=True,
    )

    # Score components
    match_score = models.FloatField(db_index=True)
    semantic_score = models.FloatField()
    skill_coverage = models.FloatField()

    # Context-based weights used
    weights_used = models.JSONField(default=dict)
    # e.g. {'skills': 0.58, 'experience': 0.32, 'education': 0.10, 'method': 'context_based'}

    # SHAP
    shap_values = models.JSONField(default=list)
    explanation = models.TextField(blank=True, null=True)

    # Metadata
    computed_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'match_results'
        unique_together = ['user', 'job']
        ordering = ['-match_score']

    def __str__(self):
        return f"{self.user.email} × {self.job.title} = {self.match_score}%"