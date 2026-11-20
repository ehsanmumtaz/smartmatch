"""
Celery tasks for job management.

compute_pending_embeddings_task:
  - Runs every 30 minutes via Celery Beat
  - Batch computes SBERT embeddings for active jobs

compute_single_job_embedding:
  - Called when employer posts a new job
  - Computes SBERT embedding in background instantly
"""
from celery import shared_task


@shared_task(name='jobs.tasks.compute_pending_embeddings_task')
def compute_pending_embeddings_task(limit: int = 50):
    from jobs.models import JobListing
    from matching.sbert_engine import get_or_compute_job_embedding

    pending = JobListing.objects.filter(
        status='active',
        embedding_status='pending',
    ).exclude(required_skills=[])[:limit]

    computed = failed = 0
    for job in pending:
        try:
            get_or_compute_job_embedding(job)
            computed += 1
        except Exception as e:
            print(f"⚠️ Embedding failed for job {job.pk}: {e}")
            failed += 1

    remaining = JobListing.objects.filter(
        status='active',
        embedding_status='pending',
    ).count()

    print(
        f"✅ Embeddings: {computed} computed, "
        f"{failed} failed, {remaining} remaining."
    )
    return {
        'computed':  computed,
        'failed':    failed,
        'remaining': remaining,
    }


@shared_task(name='jobs.tasks.compute_single_job_embedding')
def compute_single_job_embedding(job_id: int):
    """Called when employer posts a new job."""
    from jobs.models import JobListing
    from matching.sbert_engine import get_or_compute_job_embedding

    try:
        job = JobListing.objects.get(pk=job_id, status='active')
        get_or_compute_job_embedding(job)
        print(f"✅ Embedding computed: {job.title}")
    except JobListing.DoesNotExist:
        print(f"⚠️ Job {job_id} not found.")
    except Exception as e:
        print(f"⚠️ Embedding error for job {job_id}: {e}")