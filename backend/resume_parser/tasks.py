"""
Celery tasks for resume processing.

process_resume_task:
  - Called immediately after file upload (non-blocking)
  - Runs full NLP pipeline in background
  - Saves skills, clears match cache, sends notification + email
  - Re-scores all existing 'applied' applications with the new resume
  - User sees spinner → skills appear when done

cleanup_failed_resumes:
  - Resets profiles stuck in 'processing' state
  - Runs daily via Celery Beat
"""
import os
from celery import shared_task
from django.conf import settings


@shared_task(bind=True, max_retries=2, name='resume_parser.tasks.process_resume')
def process_resume_task(self, resume_profile_id: int):
    from .models import ResumeProfile, ExtractedSkill
    from .nlp_pipeline import run_nlp_pipeline

    try:
        resume_profile = ResumeProfile.objects.get(pk=resume_profile_id)
    except ResumeProfile.DoesNotExist:
        print(f"ResumeProfile {resume_profile_id} not found.")
        return

    file_path = os.path.join(
        settings.MEDIA_ROOT,
        str(resume_profile.resume_file),
    )

    if not os.path.exists(file_path):
        resume_profile.processing_status = 'failed'
        resume_profile.error_message     = 'Resume file not found on disk.'
        resume_profile.save()
        return

    try:
        # ── 1. Run NLP Pipeline ───────────────────────────────────
        pipeline_result = run_nlp_pipeline(file_path)

        if not pipeline_result['success']:
            resume_profile.processing_status = 'failed'
            resume_profile.error_message     = pipeline_result['error']
            resume_profile.save()
            return

        # ── 2. Save extracted text sections ──────────────────────
        sections = pipeline_result['sections']
        resume_profile.raw_text          = pipeline_result['raw_text']
        resume_profile.skills_text       = sections.get('skills', '')
        resume_profile.experience_text   = sections.get('experience', '')
        resume_profile.education_text    = sections.get('education', '')
        resume_profile.projects_text     = sections.get('projects', '')
        resume_profile.summary_text      = sections.get('summary', '')
        resume_profile.experience_level  = pipeline_result['experience_level']
        resume_profile.education_degree  = pipeline_result['education_degree']
        resume_profile.processing_status = 'completed'
        resume_profile.save()

        # ── 3. Save extracted skills ──────────────────────────────
        ExtractedSkill.objects.filter(resume_profile=resume_profile).delete()

        skills_to_create = [
            ExtractedSkill(
                resume_profile=resume_profile,
                skill_name=s['skill_name'],
                canonical_name=s['canonical_name'],
                confidence=s['confidence'],
                source_section=s['source_section'],
            )
            for s in pipeline_result['skills']
        ]
        ExtractedSkill.objects.bulk_create(skills_to_create)
        skills_count = len(skills_to_create)

        # ── 4. Clear stale match cache ────────────────────────────
        try:
            from matching.models import MatchResult
            deleted = MatchResult.objects.filter(
                user=resume_profile.user,
            ).delete()[0]
            print(f"✅ Cleared {deleted} stale match results")
        except Exception as e:
            print(f"⚠️ Cache clear error: {e}")

        # ── 5. Re-score existing applications with the new resume ─
        try:
            from jobs.models import Application
            from matching.sbert_engine import run_full_match

            applications = Application.objects.filter(
                applicant=resume_profile.user,
                status__in=['applied', 'shortlisted', 'interviewing', 'offered'],
            ).select_related('job')
            print(f"DEBUG re-score: user={resume_profile.user.email} id={resume_profile.user.id} found={applications.count()}")
            rescored = 0
            for app in applications:
                try:
                    result = run_full_match(resume_profile, app.job)
                    app.match_score      = result.get('match_score')
                    app.semantic_score   = result.get('semantic_score')
                    app.skill_coverage   = result.get('skill_coverage')
                    app.shap_values      = result.get('shap_values', [])
                    app.shap_explanation = result.get('explanation', '')
                    app.save(update_fields=[
                        'match_score', 'semantic_score', 'skill_coverage',
                        'shap_values', 'shap_explanation',
                    ])
                    rescored += 1
                except Exception as e:
                    print(f"⚠️ Re-score failed for application {app.id}: {e}")

            print(f"✅ Re-scored {rescored} existing application(s) for {resume_profile.user.email}")
        except Exception as e:
            print(f"⚠️ Application re-scoring error: {e}")

        # ── 6. In-app notification ────────────────────────────────
        try:
            from dashboard.utils import create_notification
            create_notification(
                user=resume_profile.user,
                notification_type='resume_processed',
                title='Resume Analysed Successfully',
                message=(
                    f"We extracted {skills_count} skills from your resume. "
                    f"Check your job matches now!"
                ),
                action_url='/dashboard/seeker',
            )
        except Exception as e:
            print(f"⚠️ Notification error: {e}")

        # ── 7. Email notification ─────────────────────────────────
        try:
            from users.utils import send_resume_processed_email
            send_resume_processed_email(
                user=resume_profile.user,
                skills_count=skills_count,
            )
            print(f"✅ Resume email sent to {resume_profile.user.email}")
        except Exception as e:
            print(f"⚠️ Resume email error: {e}")

        print(
            f"✅ Resume processed: {resume_profile.user.email}"
            f" — {skills_count} skills extracted."
        )

    except Exception as exc:
        resume_profile.processing_status = 'failed'
        resume_profile.error_message     = str(exc)
        resume_profile.save()
        print(f"❌ Resume task failed for {resume_profile_id}: {exc}")
        raise self.retry(exc=exc, countdown=60)


@shared_task(name='resume_parser.tasks.cleanup_failed_resumes')
def cleanup_failed_resumes():
    """Reset resumes stuck in 'processing' for more than 30 minutes."""
    from django.utils import timezone
    from datetime import timedelta
    from .models import ResumeProfile

    cutoff  = timezone.now() - timedelta(minutes=30)
    updated = ResumeProfile.objects.filter(
        processing_status='processing',
        updated_at__lt=cutoff,
    ).update(
        processing_status='failed',
        error_message='Processing timed out. Please try uploading again.',
    )
    print(f"✅ Reset {updated} stuck resume profiles.")
    return updated