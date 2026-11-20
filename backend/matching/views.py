from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from jobs.models import JobListing, Application
from resume_parser.models import ResumeProfile
from .models import MatchResult
from .sbert_engine import (
    run_full_match,
    get_or_compute_job_embedding,
    compute_context_weights,
)
from django.db.models import Q



# ─────────────────────────────────────────
# GET MATCH RESULTS
# ─────────────────────────────────────────

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_match_results(request):
    """
    GET /api/matching/results/
    OPTIMISED VERSION:
    - Only matches jobs that already have SBERT embeddings computed
    - Only matches IT jobs (jobs with at least 1 required skill)
    - Uses cached MatchResult from DB first (instant)
    - Computes maximum 15 new matches per request (fast)
    - Returns top 20 by score
    """
    # ── Force cache clear if ?refresh=true ───────────────
    if request.query_params.get('refresh') == 'true':
        try:
            MatchResult.objects.filter(user=request.user).delete()
            print(f"Cache cleared on refresh request for {request.user.email}")
        except Exception as e:
            print(f"Cache clear error: {e}")

    if request.user.role != 'job_seeker':
        return Response(
            {'error': 'Only job seekers can get match results.'},
            status=status.HTTP_403_FORBIDDEN,
        )

    # Check resume exists
    try:
        resume_profile = ResumeProfile.objects.prefetch_related('skills').get(
            user=request.user,
            processing_status='completed',
        )
    except ResumeProfile.DoesNotExist:
        return Response(
            {'error': 'Please upload your resume first.', 'has_resume': False, 'matches': []},
            status=status.HTTP_200_OK,
        )

    user_skills = list(resume_profile.skills.values_list('canonical_name', flat=True))
    if not user_skills:
        return Response(
            {'error': 'No skills found in your resume. Please re-upload.', 'matches': []},
            status=status.HTTP_200_OK,
        )

    # ── Key filter: only IT jobs with embeddings ──────────────
    # required_skills != [] filters out non-IT Kaggle jobs
    # embedding_status = completed means no SBERT compute needed per job
    active_jobs = list(
        JobListing.objects.filter(
            status='active',
        )
        .filter(
            # Include jobs with completed embeddings OR employer-posted jobs
            Q(embedding_status='completed') | Q(source='employer')
        )
        .exclude(required_skills=[])
        .exclude(required_skills__isnull=True)
        .select_related('employer')
        .order_by('-created_at')[:150]
    )

    if not active_jobs:
        return Response(
            {'message': 'No active IT jobs found.', 'matches': []},
            status=status.HTTP_200_OK,
        )

    # ── User application status ───────────────────────────────
    applied_job_ids = set(
        Application.objects.filter(
            applicant=request.user,
            status__in=['applied', 'shortlisted', 'interviewing', 'offered'],
        ).values_list('job_id', flat=True)
    )
    saved_job_ids = set(
        Application.objects.filter(
            applicant=request.user, status='saved',
        ).values_list('job_id', flat=True)
    )

    # ── Load all cached results for this user ─────────────────
    cached_map = {
        mr.job_id: mr
        for mr in MatchResult.objects.filter(
            user=request.user,
            job__in=active_jobs,
        )
    }

    match_results = []
    new_computations = 0
    MAX_NEW_PER_REQUEST = 15  # compute max 15 new ones per load

    for job in active_jobs:
        try:
            if job.pk in cached_map:
                # ── Use cached result — instant, no SBERT needed ──
                mr = cached_map[job.pk]
                score_color = (
                    'green' if mr.match_score >= 70 else
                    'amber' if mr.match_score >= 40 else
                    'red'
                )
                match_results.append({
                    'job_id':          job.pk,
                    'title':           job.title,
                    'company':         job.company,
                    'location':        job.location,
                    'job_type':        job.job_type,
                    'experience_level':job.experience_level,
                    'salary_range':    job.salary_range or 'Competitive',
                    'required_skills': job.required_skills,
                    'description':     job.description[:300],
                    'posted_at':       job.created_at.strftime('%Y-%m-%d'),
                    'is_applied':      job.pk in applied_job_ids,
                    'is_saved':        job.pk in saved_job_ids,
                    'match_score':     mr.match_score,
                    'semantic_score':  mr.semantic_score,
                    'skill_coverage':  mr.skill_coverage,
                    'score_color':     score_color,
                    'weights_used':    mr.weights_used,
                    'shap_values':     mr.shap_values,
                    'explanation':     mr.explanation,
                })

            elif new_computations < MAX_NEW_PER_REQUEST:
                # ── Compute fresh result ──────────────────────────
                result = run_full_match(resume_profile, job)
                new_computations += 1

                # Cache it
                MatchResult.objects.update_or_create(
                    user=request.user,
                    job=job,
                    defaults={
                        'match_score':    result['match_score'],
                        'semantic_score': result['semantic_score'],
                        'skill_coverage': result['skill_coverage'],
                        'weights_used':   result['weights_used'],
                        'shap_values':    result['shap_values'],
                        'explanation':    result['explanation'],
                    },
                )

                match_results.append({
                    'job_id':          job.pk,
                    'title':           job.title,
                    'company':         job.company,
                    'location':        job.location,
                    'job_type':        job.job_type,
                    'experience_level':job.experience_level,
                    'salary_range':    job.salary_range or 'Competitive',
                    'required_skills': job.required_skills,
                    'description':     job.description[:300],
                    'posted_at':       job.created_at.strftime('%Y-%m-%d'),
                    'is_applied':      job.pk in applied_job_ids,
                    'is_saved':        job.pk in saved_job_ids,
                    'match_score':     result['match_score'],
                    'semantic_score':  result['semantic_score'],
                    'skill_coverage':  result['skill_coverage'],
                    'score_color':     result['score_color'],
                    'weights_used':    result['weights_used'],
                    'shap_values':     result['shap_values'],
                    'explanation':     result['explanation'],
                })

        except Exception as e:
            print(f"Match error for job {job.pk}: {e}")
            continue

    # Sort by score descending, return top 20
    match_results.sort(key=lambda x: x['match_score'], reverse=True)

    return Response(
        {
            'total_jobs_scanned':  len(match_results),
            'new_computed':        new_computations,
            'cached_used':         len(match_results) - new_computations,
            'matches_returned':    len(match_results[:20]),
            'user_skills':         user_skills,
            'user_skills_count':   len(user_skills),
            'matches':             match_results[:20],
        },
        status=status.HTTP_200_OK,
    )


# ─────────────────────────────────────────
# SINGLE JOB MATCH
# ─────────────────────────────────────────

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_single_job_match(request, pk):
    """
    GET /api/matching/job/<id>/
    Compute and return match score for one specific job.
    Used by the Job Detail page to show full SHAP analysis.
    """
    if request.user.role != 'job_seeker':
        return Response(
            {'error': 'Only job seekers can get match scores.'},
            status=status.HTTP_403_FORBIDDEN,
        )

    try:
        job = JobListing.objects.get(pk=pk)
    except JobListing.DoesNotExist:
        return Response(
            {'error': 'Job not found.'},
            status=status.HTTP_404_NOT_FOUND,
        )

    try:
        resume_profile = ResumeProfile.objects.prefetch_related('skills').get(
            user=request.user,
            processing_status='completed',
        )
    except ResumeProfile.DoesNotExist:
        return Response(
            {'error': 'Please upload your resume first to see match scores.'},
            status=status.HTTP_404_NOT_FOUND,
        )

    try:
        result = run_full_match(resume_profile, job)

        return Response(
            {
                'job_id':          job.pk,
                'job_title':       job.title,
                'match_score':     result['match_score'],
                'semantic_score':  result['semantic_score'],
                'skill_coverage':  result['skill_coverage'],
                'score_color':     result['score_color'],
                'weights_used':    result['weights_used'],
                'shap_values':     result['shap_values'],
                'explanation':     result['explanation'],
                'user_skills':     result['user_skills'],
                'required_skills': result['job_skills'],
            },
            status=status.HTTP_200_OK,
        )

    except Exception as e:
        return Response(
            {'error': f'Match computation failed: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )


# ─────────────────────────────────────────
# PRE-COMPUTE ALL JOB EMBEDDINGS
# ─────────────────────────────────────────

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def compute_all_embeddings(request):
    """
    POST /api/matching/compute-embeddings/
    Pre-compute SBERT embeddings for all jobs that don't have one.
    Use this after importing many jobs (Kaggle dataset, scrapers).
    Admin or employer only.
    """
    if not (
        request.user.role in ['admin', 'employer']
        or request.user.is_staff
    ):
        return Response(
            {'error': 'Not authorized.'},
            status=status.HTTP_403_FORBIDDEN,
        )

    pending_jobs = JobListing.objects.filter(
        embedding_status__in=['pending', 'failed'],
        status='active',
    )

    computed = 0
    failed   = 0

    for job in pending_jobs:
        try:
            get_or_compute_job_embedding(job)
            computed += 1
        except Exception as e:
            print(f"Embedding failed for job {job.pk}: {e}")
            failed += 1

    return Response(
        {
            'message':  f'Embeddings computed for {computed} jobs.',
            'computed': computed,
            'failed':   failed,
            'total':    pending_jobs.count(),
        },
        status=status.HTTP_200_OK,
    )


# ─────────────────────────────────────────
# BACKFILL — RECOMPUTE EXISTING SCORES
# ─────────────────────────────────────────

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def backfill_match_scores(request):
    """
    POST /api/matching/backfill/
    Recompute match scores for all existing applications
    that have null scores (applied before AI was ready).
    """
    updated = 0
    failed  = 0

    applications = Application.objects.filter(
        match_score__isnull=True,
        status__in=['applied', 'shortlisted', 'interviewing', 'offered'],
    ).select_related('job', 'applicant')

    for app in applications:
        try:
            resume_profile = ResumeProfile.objects.prefetch_related('skills').get(
                user=app.applicant,
                processing_status='completed',
            )

            user_skills = list(
                resume_profile.skills.values_list('canonical_name', flat=True)
            )
            if not user_skills:
                failed += 1
                continue

            result = run_full_match(resume_profile, app.job)

            app.match_score    = result['match_score']
            app.semantic_score = result['semantic_score']
            app.skill_coverage = result['skill_coverage']
            app.weights_used   = result['weights_used']
            app.shap_values    = result['shap_values']
            app.shap_explanation = result['explanation']
            app.save(update_fields=[
                'match_score', 'semantic_score', 'skill_coverage',
                'weights_used', 'shap_values', 'shap_explanation',
                'updated_at',
            ])
            updated += 1

        except ResumeProfile.DoesNotExist:
            failed += 1
        except Exception as e:
            print(f"Backfill failed for application {app.pk}: {e}")
            failed += 1

    return Response(
        {
            'message': 'Backfill complete.',
            'updated': updated,
            'failed':  failed,
            'total':   applications.count(),
        },
        status=status.HTTP_200_OK,
    )


# ─────────────────────────────────────────
# WEIGHTS DEMO — For supervisor demo
# ─────────────────────────────────────────

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def weights_demo(request, pk):
    """
    GET /api/matching/weights-demo/<job_id>/
    Shows the context-based weights computed for a job.
    Great for demonstrating the algorithm to your supervisor.
    Shows: raw similarities, softmax weights, explanation of why.
    """
    try:
        job = JobListing.objects.get(pk=pk)
    except JobListing.DoesNotExist:
        return Response(
            {'error': 'Job not found.'},
            status=status.HTTP_404_NOT_FOUND,
        )

    weights = compute_context_weights(job.description)

    return Response(
        {
            'job_id':    job.pk,
            'job_title': job.title,
            'algorithm': 'context_based_softmax',
            'explanation': (
                'Weights are computed by comparing the job description against '
                'section prototype embeddings using SBERT cosine similarity, '
                'then normalized with softmax. No hardcoded role categories.'
            ),
            'computed_weights': {
                'skills':     round(weights['skills'] * 100, 1),
                'experience': round(weights['experience'] * 100, 1),
                'education':  round(weights['education'] * 100, 1),
            },
            'raw_similarities': {
                k: round(v, 4)
                for k, v in weights.get('raw_similarities', {}).items()
            },
            'description_preview': job.description[:200] + '...',
        },
        status=status.HTTP_200_OK,
    )

# ─────────────────────────────────────────
# ADD THIS TO backend/matching/views.py
# FR-25: Cold-Start keyword matching for users without a resume
# ─────────────────────────────────────────

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def cold_start_match(request):
    """
    POST /api/matching/cold-start/
    Body: { skills: ["Python", "Django", "React"] }

    For seekers without a resume — computes keyword-overlap
    match scores against active jobs. Returns top 20.
    Shows disclaimer on frontend: full SBERT after resume upload.
    """
    selected_skills = request.data.get('skills', [])

    if not selected_skills:
        return Response({'matches': [], 'message': 'No skills provided.'})

    if len(selected_skills) > 30:
        selected_skills = selected_skills[:30]

    from jobs.models import JobListing
    from django.db.models import Q

    # Only IT jobs with skills
    active_jobs = list(
        JobListing.objects.filter(
            status='active',
        )
        .exclude(required_skills=[])
        .exclude(required_skills__isnull=True)
        .order_by('-created_at')[:200]
    )

    user_skills_lower = [s.lower() for s in selected_skills]
    results = []

    for job in active_jobs:
        if not job.required_skills:
            continue

        required_lower = [s.lower() for s in job.required_skills]

        # Count matching skills (case-insensitive, partial match)
        matched = []
        for us in user_skills_lower:
            for rs in required_lower:
                if us in rs or rs in us:
                    matched.append(rs)
                    break

        if not matched:
            continue

        # Simple keyword coverage score
        coverage = len(matched) / len(required_lower) if required_lower else 0
        score    = round(coverage * 100, 1)

        if score < 5:
            continue

        results.append({
            'job_id':           job.pk,
            'title':            job.title,
            'company':          job.company,
            'location':         job.location,
            'job_type':         job.job_type,
            'experience_level': job.experience_level,
            'salary_range':     job.salary_range or 'Competitive',
            'required_skills':  job.required_skills,
            'description':      job.description[:300],
            'posted_at':        job.created_at.strftime('%Y-%m-%d'),
            'is_applied':       False,
            'is_saved':         False,
            'match_score':      score,
            'semantic_score':   score,
            'skill_coverage':   score,
            'score_color':      'green' if score >= 70 else 'amber' if score >= 40 else 'red',
            'weights_used':     {'skills': 1.0, 'experience': 0.0, 'education': 0.0, 'method': 'keyword'},
            'shap_values':      [],
            'explanation':      (
                f'Keyword match: {len(matched)} of {len(required_lower)} required skills matched. '
                f'Upload your resume for full SBERT semantic scoring.'
            ),
        })

    # Sort by score descending, return top 20
    results.sort(key=lambda x: x['match_score'], reverse=True)

    return Response({
        'matches':        results[:20],
        'total_scanned':  len(active_jobs),
        'is_cold_start':  True,
        'disclaimer':     'Keyword-overlap matching only. Upload your resume for AI-powered SBERT semantic matching.',
    })