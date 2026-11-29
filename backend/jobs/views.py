from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from django.utils import timezone
from django.db.models import Q

from .models import JobListing, Application
from .serializers import (
    JobListingSerializer,
    JobListingCreateSerializer,
    JobListingSummarySerializer,
    ApplicationSerializer,
    CandidateSerializer,
)
from .permissions import (
    IsJobSeeker,
    IsEmployer,
    IsJobOwner,
    IsAdminUser,
)


# ─────────────────────────────────────────
# JOB LISTING ENDPOINTS
# ─────────────────────────────────────────

@api_view(['GET', 'POST'])
@permission_classes([AllowAny])
def jobs_list_create(request):
    """
    GET  /api/jobs/  → List all active jobs (public)
    POST /api/jobs/  → Create a new job (employer only)
    """
    if request.method == 'GET':
        jobs = JobListing.objects.filter(status='active').select_related('employer')

        search = request.query_params.get('search', '').strip()
        if search:
            jobs = jobs.filter(
                Q(title__icontains=search)    |
                Q(company__icontains=search)  |
                Q(location__icontains=search) |
                Q(description__icontains=search)
            )

        job_type = request.query_params.get('job_type', '').strip()
        if job_type:
            jobs = jobs.filter(job_type=job_type)

        experience_level = request.query_params.get('experience_level', '').strip()
        if experience_level:
            jobs = jobs.filter(experience_level=experience_level)

        location = request.query_params.get('location', '').strip()
        if location:
            jobs = jobs.filter(location__icontains=location)

        source = request.query_params.get('source', '').strip()
        if source:
            jobs = jobs.filter(source=source)

        skill = request.query_params.get('skill', '').strip()
        if skill:
            jobs = jobs.filter(required_skills__icontains=skill)

        sort_by = request.query_params.get('sort', '-created_at')
        valid_sorts = ['created_at', '-created_at', 'title', '-title']
        if sort_by in valid_sorts:
            jobs = jobs.order_by(sort_by)
        else:
            jobs = jobs.order_by('-created_at')

        page      = int(request.query_params.get('page', 1))
        page_size = int(request.query_params.get('page_size', 20))
        start     = (page - 1) * page_size
        end       = start + page_size
        total     = jobs.count()
        jobs_page = jobs[start:end]

        serializer = JobListingSerializer(
            jobs_page,
            many=True,
            context={'request': request},
        )

        return Response({
            'count':       total,
            'page':        page,
            'page_size':   page_size,
            'total_pages': (total + page_size - 1) // page_size,
            'results':     serializer.data,
        }, status=status.HTTP_200_OK)

    elif request.method == 'POST':
        if not request.user.is_authenticated:
            return Response(
                {'error': 'Authentication required.'},
                status=status.HTTP_401_UNAUTHORIZED,
            )
        if request.user.role != 'employer':
            return Response(
                {'error': 'Only employers can post jobs.'},
                status=status.HTTP_403_FORBIDDEN,
            )

        serializer = JobListingCreateSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(
                {'errors': serializer.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )

        company = (
            request.data.get('company', '').strip()
            or request.user.full_name
        )

        job = serializer.save(
            employer=request.user,
            company=company,
            source='employer',
            status='active',
        )

        # ── Auto-compute SBERT embedding immediately ──────────
        try:
            from jobs.tasks import compute_single_job_embedding
            compute_single_job_embedding.delay(job.pk)
            print(f"⚡ Embedding queued for: {job.title}")
        except Exception as e:
            print(f"⚠️ Could not queue embedding task: {e}")

        return Response(
            JobListingSerializer(job, context={'request': request}).data,
            status=status.HTTP_201_CREATED,
        )


@api_view(['GET', 'PUT', 'PATCH', 'DELETE'])
@permission_classes([AllowAny])
def job_detail(request, pk):
    """
    GET    /api/jobs/<id>/  → Job detail (public)
    PUT    /api/jobs/<id>/  → Full update (employer owner only)
    PATCH  /api/jobs/<id>/  → Partial update (employer owner only)
    DELETE /api/jobs/<id>/  → Close job (employer owner only)
    """
    try:
        job = JobListing.objects.select_related('employer').get(pk=pk)
    except JobListing.DoesNotExist:
        return Response(
            {'error': 'Job not found.'},
            status=status.HTTP_404_NOT_FOUND,
        )

    if request.method == 'GET':
        serializer = JobListingSerializer(job, context={'request': request})
        return Response(serializer.data, status=status.HTTP_200_OK)

    if not request.user.is_authenticated:
        return Response(
            {'error': 'Authentication required.'},
            status=status.HTTP_401_UNAUTHORIZED,
        )
    if request.user.role != 'employer':
        return Response(
            {'error': 'Only employers can modify job listings.'},
            status=status.HTTP_403_FORBIDDEN,
        )
    if job.employer != request.user:
        return Response(
            {'error': 'You can only modify your own job listings.'},
            status=status.HTTP_403_FORBIDDEN,
        )

    if request.method in ['PUT', 'PATCH']:
        partial    = request.method == 'PATCH'
        serializer = JobListingCreateSerializer(
            job,
            data=request.data,
            partial=partial,
        )
        if not serializer.is_valid():
            return Response(
                {'errors': serializer.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )
        serializer.save()

        # Invalidate cached embedding so it recomputes
        job.embedding        = None
        job.embedding_status = 'pending'
        job.save(update_fields=['embedding', 'embedding_status'])

        # Old match scores for this job are no longer valid
        from matching.models import MatchResult
        MatchResult.objects.filter(job=job).delete()

        return Response(
            JobListingSerializer(job, context={'request': request}).data,
            status=status.HTTP_200_OK,
        )

    elif request.method == 'DELETE':
        job.status = 'closed'
        job.save(update_fields=['status'])
        return Response(
            {'message': 'Job listing has been closed successfully.'},
            status=status.HTTP_200_OK,
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_jobs(request):
    """GET /api/jobs/my-jobs/ — Employer's own jobs."""
    if request.user.role != 'employer':
        return Response(
            {'error': 'Only employers can access this endpoint.'},
            status=status.HTTP_403_FORBIDDEN,
        )

    jobs = JobListing.objects.filter(
        employer=request.user,
    ).exclude(status='pending').order_by('-created_at')

    serializer = JobListingSerializer(
        jobs,
        many=True,
        context={'request': request},
    )
    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def employer_stats(request):
    """GET /api/jobs/stats/ — Employer dashboard statistics."""
    if request.user.role != 'employer':
        return Response(
            {'error': 'Only employers can access this endpoint.'},
            status=status.HTTP_403_FORBIDDEN,
        )

    all_jobs = JobListing.objects.filter(employer=request.user)
    all_apps = Application.objects.filter(
        job__employer=request.user,
        status__in=['applied', 'shortlisted', 'interviewing', 'offered', 'rejected'],
    )

    from datetime import timedelta
    week_ago    = timezone.now() - timedelta(days=7)
    weekly_apps = all_apps.filter(applied_at__gte=week_ago).count()

    return Response({
        'total_jobs':             all_jobs.count(),
        'active_jobs':            all_jobs.filter(status='active').count(),
        'paused_jobs':            all_jobs.filter(status='paused').count(),
        'closed_jobs':            all_jobs.filter(status='closed').count(),
        'total_applications':     all_apps.count(),
        'applications_this_week': weekly_apps,
        'shortlisted':            all_apps.filter(status='shortlisted').count(),
        'offered':                all_apps.filter(status='offered').count(),
    }, status=status.HTTP_200_OK)


@api_view(['PATCH'])
@permission_classes([IsAuthenticated])
def toggle_job_status(request, pk):
    """PATCH /api/jobs/<id>/toggle-status/ — Toggle active/paused."""
    if request.user.role != 'employer':
        return Response(
            {'error': 'Only employers can change job status.'},
            status=status.HTTP_403_FORBIDDEN,
        )

    try:
        job = JobListing.objects.get(pk=pk, employer=request.user)
    except JobListing.DoesNotExist:
        return Response(
            {'error': 'Job not found or you do not own this job.'},
            status=status.HTTP_404_NOT_FOUND,
        )

    if job.status == 'active':
        job.status = 'paused'
        message = 'Job paused. It will not appear in search results.'
    elif job.status == 'paused':
        job.status = 'active'
        message = 'Job is now active and visible to job seekers.'
    else:
        return Response(
            {'error': f'Cannot toggle a {job.status} job.'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    job.save(update_fields=['status'])

    return Response({
        'message': message,
        'status':  job.status,
        'job_id':  job.pk,
    }, status=status.HTTP_200_OK)


# ─────────────────────────────────────────
# ADMIN JOB APPROVAL
# ─────────────────────────────────────────

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def pending_jobs(request):
    """GET /api/jobs/pending/ — List scraped jobs awaiting admin approval."""
    if not (request.user.role == 'admin' or request.user.is_staff):
        return Response(
            {'error': 'Only admins can access pending jobs.'},
            status=status.HTTP_403_FORBIDDEN,
        )

    jobs = JobListing.objects.filter(status='pending').order_by('-created_at')
    serializer = JobListingSerializer(jobs, many=True, context={'request': request})

    return Response({
        'count':   jobs.count(),
        'results': serializer.data,
    }, status=status.HTTP_200_OK)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def approve_job(request, pk):
    """POST /api/jobs/<id>/approve/ — Admin approves scraped job."""
    if not (request.user.role == 'admin' or request.user.is_staff):
        return Response(
            {'error': 'Only admins can approve jobs.'},
            status=status.HTTP_403_FORBIDDEN,
        )

    try:
        job = JobListing.objects.get(pk=pk, status='pending')
    except JobListing.DoesNotExist:
        return Response(
            {'error': 'Job not found or not in pending status.'},
            status=status.HTTP_404_NOT_FOUND,
        )

    job.status      = 'active'
    job.approved_by = request.user
    job.approved_at = timezone.now()
    job.save(update_fields=['status', 'approved_by', 'approved_at'])

    return Response({
        'message': f'Job "{job.title}" has been approved.',
        'job_id':  job.pk,
    }, status=status.HTTP_200_OK)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def reject_job(request, pk):
    """POST /api/jobs/<id>/reject/ — Admin rejects scraped job."""
    if not (request.user.role == 'admin' or request.user.is_staff):
        return Response(
            {'error': 'Only admins can reject jobs.'},
            status=status.HTTP_403_FORBIDDEN,
        )

    try:
        job = JobListing.objects.get(pk=pk)
    except JobListing.DoesNotExist:
        return Response(
            {'error': 'Job not found.'},
            status=status.HTTP_404_NOT_FOUND,
        )

    reason     = request.data.get('reason', '').strip()
    job.status = 'rejected'
    job.save(update_fields=['status'])

    return Response({
        'message': f'Job "{job.title}" has been rejected.',
        'reason':  reason,
    }, status=status.HTTP_200_OK)


# ─────────────────────────────────────────
# APPLICATION ENDPOINTS
# ─────────────────────────────────────────

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def apply_to_job(request, pk):
    """
    POST /api/jobs/<id>/apply/
    Job seeker applies to a job.
    Computes and stores match score at application time.
    """
    if request.user.role != 'job_seeker':
        return Response(
            {'error': 'Only job seekers can apply to jobs.'},
            status=status.HTTP_403_FORBIDDEN,
        )

    try:
        job = JobListing.objects.get(pk=pk, status='active')
    except JobListing.DoesNotExist:
        return Response(
            {'error': 'Job not found or no longer active.'},
            status=status.HTTP_404_NOT_FOUND,
        )

    existing = Application.objects.filter(
        job=job,
        applicant=request.user,
    ).first()

    if existing:
        if existing.status == 'saved':
            existing.status = 'applied'
            existing.save(update_fields=['status', 'updated_at'])
            return Response(
                ApplicationSerializer(existing).data,
                status=status.HTTP_200_OK,
            )
        if existing.status == 'withdrawn':
            existing.status = 'applied'
            existing.save(update_fields=['status', 'updated_at'])
            return Response(
                ApplicationSerializer(existing).data,
                status=status.HTTP_200_OK,
            )
        return Response(
            {'error': 'You have already applied to this job.'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    # Compute match score
    match_score    = None
    semantic_score = None
    skill_coverage = None
    weights_used   = None
    shap_values    = None
    explanation    = None

    try:
        from resume_parser.models import ResumeProfile
        from matching.sbert_engine import run_full_match

        resume_profile = ResumeProfile.objects.prefetch_related('skills').get(
            user=request.user,
            processing_status='completed',
        )

        result         = run_full_match(resume_profile, job)
        match_score    = result['match_score']
        semantic_score = result['semantic_score']
        skill_coverage = result['skill_coverage']
        weights_used   = result['weights_used']
        shap_values    = result['shap_values']
        explanation    = result['explanation']

    except Exception as e:
        import traceback
        print(f"Score computation on apply failed: {e}")
        print(traceback.format_exc())

    application = Application.objects.create(
        job=job,
        applicant=request.user,
        status='applied',
        match_score=match_score,
        semantic_score=semantic_score,
        skill_coverage=skill_coverage,
        weights_used=weights_used,
        shap_values=shap_values,
        shap_explanation=explanation,
    )

    # Notify employer
    try:
        from dashboard.utils import create_notification
        if job.employer:
            create_notification(
                user=job.employer,
                notification_type='application_received',
                title='New Application Received',
                message=(
                    f"{request.user.full_name} applied to your "
                    f'"{job.title}" position.'
                ),
                action_url='/dashboard/employer/candidates',
            )
    except Exception as e:
        print(f"Apply notification error: {e}")

    # ── NEW: Send email to employer ──────────────────────
    try:
        from users.utils import send_application_received_email
        if job.employer:
            send_application_received_email(
                employer=job.employer,
                applicant_name=request.user.full_name,
                job_title=job.title,
                match_score=match_score,
            )
    except Exception as e:
        print(f"Application email error: {e}")

    return Response(
        ApplicationSerializer(application).data,
        status=status.HTTP_201_CREATED,
    )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def save_job(request, pk):
    """
    POST /api/jobs/<id>/save/
    Toggle save/unsave a job.
    If already applied — returns 200 with a message (not 400).
    """
    if request.user.role != 'job_seeker':
        return Response(
            {'error': 'Only job seekers can save jobs.'},
            status=status.HTTP_403_FORBIDDEN,
        )

    try:
        job = JobListing.objects.get(pk=pk)
    except JobListing.DoesNotExist:
        return Response(
            {'error': 'Job not found.'},
            status=status.HTTP_404_NOT_FOUND,
        )

    existing = Application.objects.filter(
        job=job,
        applicant=request.user,
    ).first()

    if existing:
        if existing.status == 'saved':
            # Unsave — delete the record
            existing.delete()
            return Response(
                {'message': 'Job removed from saved.', 'saved': False},
                status=status.HTTP_200_OK,
            )

        # ── FIX: already applied / shortlisted / etc ──
        # Instead of 400, return graceful 200 so frontend
        # knows the job is "effectively saved" via application
        return Response(
            {
                'message':    f'You have already {existing.status} this job.',
                'saved':      False,
                'is_applied': True,
                'status':     existing.status,
            },
            status=status.HTTP_200_OK,
        )

    # Create new saved record
    Application.objects.create(
        job=job,
        applicant=request.user,
        status='saved',
    )

    return Response(
        {'message': 'Job saved successfully.', 'saved': True},
        status=status.HTTP_201_CREATED,
    )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_applications(request):
    """GET /api/jobs/applications/my/ — Seeker's own applications."""
    if request.user.role != 'job_seeker':
        return Response(
            {'error': 'Only job seekers can view their applications.'},
            status=status.HTTP_403_FORBIDDEN,
        )

    applications = Application.objects.filter(
        applicant=request.user,
    ).select_related('job', 'job__employer')

    status_filter = request.query_params.get('status', '').strip()
    if status_filter:
        applications = applications.filter(status=status_filter)

    serializer = ApplicationSerializer(applications, many=True)

    return Response({
        'count':   applications.count(),
        'results': serializer.data,
    }, status=status.HTTP_200_OK)


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def withdraw_application(request, pk):
    """DELETE /api/jobs/applications/<id>/withdraw/ — Seeker withdraws."""
    if request.user.role != 'job_seeker':
        return Response(
            {'error': 'Only job seekers can withdraw applications.'},
            status=status.HTTP_403_FORBIDDEN,
        )

    try:
        application = Application.objects.get(
            pk=pk,
            applicant=request.user,
        )
    except Application.DoesNotExist:
        return Response(
            {'error': 'Application not found.'},
            status=status.HTTP_404_NOT_FOUND,
        )

    if application.status not in ['applied', 'saved']:
        return Response(
            {'error': f'Cannot withdraw an application with status "{application.status}".'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    application.status = 'withdrawn'
    application.save(update_fields=['status', 'updated_at'])

    return Response(
        {'message': 'Application withdrawn successfully.'},
        status=status.HTTP_200_OK,
    )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def job_candidates(request, pk):
    """GET /api/jobs/<id>/candidates/ — Employer sees applicants."""
    if request.user.role != 'employer':
        return Response(
            {'error': 'Only employers can view candidates.'},
            status=status.HTTP_403_FORBIDDEN,
        )

    try:
        job = JobListing.objects.get(pk=pk, employer=request.user)
    except JobListing.DoesNotExist:
        return Response(
            {'error': 'Job not found or you do not own this job.'},
            status=status.HTTP_404_NOT_FOUND,
        )

    applications = Application.objects.filter(
        job=job,
        status__in=['applied', 'shortlisted', 'interviewing', 'rejected', 'offered'],
    ).select_related('applicant').order_by('-match_score')

    status_filter = request.query_params.get('status', '').strip()
    if status_filter:
        applications = applications.filter(status=status_filter)

    serializer = CandidateSerializer(applications, many=True)

    return Response({
        'job_id':    job.pk,
        'job_title': job.title,
        'count':     applications.count(),
        'results':   serializer.data,
    }, status=status.HTTP_200_OK)


@api_view(['PATCH'])
@permission_classes([IsAuthenticated])
def update_application_status(request, pk):
    """PATCH /api/jobs/applications/<id>/status/ — Employer updates candidate status."""
    if request.user.role != 'employer':
        return Response(
            {'error': 'Only employers can update application status.'},
            status=status.HTTP_403_FORBIDDEN,
        )

    try:
        application = Application.objects.select_related(
            'job', 'applicant'
        ).get(pk=pk)
    except Application.DoesNotExist:
        return Response(
            {'error': 'Application not found.'},
            status=status.HTTP_404_NOT_FOUND,
        )

    if application.job.employer != request.user:
        return Response(
            {'error': 'You can only manage applications for your own jobs.'},
            status=status.HTTP_403_FORBIDDEN,
        )

    new_status     = request.data.get('status', '').strip().lower()
    valid_statuses = ['shortlisted', 'interviewing', 'rejected', 'offered']

    if new_status not in valid_statuses:
        return Response(
            {'error': f'Status must be one of: {", ".join(valid_statuses)}'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    old_status         = application.status
    application.status = new_status
    application.save(update_fields=['status', 'updated_at'])

    # Notify applicant
    try:
        from dashboard.utils import create_notification
        status_messages = {
            'shortlisted':  f'Congratulations! You have been shortlisted for "{application.job.title}".',
            'interviewing': f'You have been invited for an interview at "{application.job.company}".',
            'offered':      f'You have received a job offer for "{application.job.title}" at "{application.job.company}"!',
            'rejected':     f'Your application for "{application.job.title}" was not selected this time.',
        }
        message = status_messages.get(
            new_status,
            f'Your application for "{application.job.title}" has been updated to {new_status}.',
        )
        create_notification(
            user=application.applicant,
            notification_type='status_changed',
            title='Application Status Update',
            message=message,
            action_url='/dashboard/seeker/applications',
        )
    except Exception as e:
        print(f"Status notification error: {e}")

    # ── NEW: Send email to applicant ────────────────────
    try:
        from users.utils import send_status_changed_email
        if new_status in ['shortlisted', 'interviewing', 'offered', 'rejected']:
            send_status_changed_email(
                applicant=application.applicant,
                job_title=application.job.title,
                company=application.job.company,
                new_status=new_status,
            )
    except Exception as e:
        print(f"Status email error: {e}")

    return Response({
        'message':     f'Application status updated to "{new_status}".',
        'application': CandidateSerializer(application).data,
        'old_status':  old_status,
        'new_status':  new_status,
    }, status=status.HTTP_200_OK)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def admin_stats(request):
    """GET /api/jobs/admin/stats/ — System-wide stats for admin dashboard."""
    if not (request.user.role == 'admin' or request.user.is_staff):
        return Response({'error': 'Admin only.'}, status=status.HTTP_403_FORBIDDEN)

    from django.utils import timezone
    from datetime import timedelta

    now      = timezone.now()
    week_ago = now - timedelta(days=7)

    return Response({
        'jobs': {
            'total':    JobListing.objects.count(),
            'active':   JobListing.objects.filter(status='active').count(),
            'pending':  JobListing.objects.filter(status='pending').count(),
            'rejected': JobListing.objects.filter(status='rejected').count(),
        },
        'by_source': {
            'employer':  JobListing.objects.filter(source='employer').count(),
            'rozee':     JobListing.objects.filter(source='rozee').count(),
            'mustakbil': JobListing.objects.filter(source='mustakbil').count(),
            'kaggle':    JobListing.objects.filter(source='kaggle').count(),
        },
        'applications': {
            'total':       Application.objects.count(),
            'this_week':   Application.objects.filter(applied_at__gte=week_ago).count(),
        },
        'embeddings': {
            'pending':   JobListing.objects.filter(embedding_status='pending').count(),
            'completed': JobListing.objects.filter(embedding_status='completed').count(),
            'failed':    JobListing.objects.filter(embedding_status='failed').count(),
        },
    }, status=status.HTTP_200_OK)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def bulk_approve_jobs(request):
    """
    POST /api/jobs/admin/bulk-approve/
    Body: { job_ids: [1, 2, 3] } or { source: 'kaggle' } to approve all from a source
    """
    if not (request.user.role == 'admin' or request.user.is_staff):
        return Response({'error': 'Admin only.'}, status=status.HTTP_403_FORBIDDEN)

    job_ids = request.data.get('job_ids', [])
    source  = request.data.get('source', '')

    if job_ids:
        jobs = JobListing.objects.filter(pk__in=job_ids, status='pending')
    elif source:
        jobs = JobListing.objects.filter(source=source, status='pending')
    else:
        return Response({'error': 'Provide job_ids or source.'}, status=status.HTTP_400_BAD_REQUEST)

    count = jobs.update(
        status='active',
        approved_by=request.user,
        approved_at=timezone.now(),
    )

    return Response({
        'message': f'{count} jobs approved and set to active.',
        'approved': count,
    }, status=status.HTTP_200_OK)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def bulk_reject_jobs(request):
    """POST /api/jobs/admin/bulk-reject/ — Reject multiple scraped jobs."""
    if not (request.user.role == 'admin' or request.user.is_staff):
        return Response({'error': 'Admin only.'}, status=status.HTTP_403_FORBIDDEN)

    job_ids = request.data.get('job_ids', [])
    if not job_ids:
        return Response({'error': 'Provide job_ids.'}, status=status.HTTP_400_BAD_REQUEST)

    count = JobListing.objects.filter(pk__in=job_ids, status='pending').update(status='rejected')
    return Response({'message': f'{count} jobs rejected.', 'rejected': count}, status=status.HTTP_200_OK)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def compute_pending_embeddings_view(request):
    """POST /api/jobs/admin/compute-embeddings/ — Batch compute SBERT embeddings."""
    if not (request.user.role == 'admin' or request.user.is_staff):
        return Response({'error': 'Admin only.'}, status=status.HTTP_403_FORBIDDEN)

    from matching.sbert_engine import get_or_compute_job_embedding

    limit   = int(request.data.get('limit', 50))
    pending = JobListing.objects.filter(
        embedding_status='pending',
        status='active',
    )[:limit]

    computed = failed = 0
    for job in pending:
        try:
            get_or_compute_job_embedding(job)
            computed += 1
        except Exception as e:
            print(f"Embedding failed for job {job.pk}: {e}")
            failed += 1

    return Response({
        'computed': computed,
        'failed':   failed,
        'remaining': JobListing.objects.filter(embedding_status='pending', status='active').count(),
    }, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def download_applicant_resume(request, application_id):
    from django.shortcuts import get_object_or_404
    from django.http import FileResponse
    import os
    from .models import Application

    app = get_object_or_404(Application, id=application_id)

    if request.user != app.job.employer:
        return Response({'error': 'Permission denied.'}, status=403)

    try:
        resume = app.applicant.resume_profile
        if not resume.resume_file:
            return Response({'error': 'No resume file on record.'}, status=404)

        file_path = resume.resume_file.path
        if not os.path.exists(file_path):
            return Response({'error': 'File missing on disk.'}, status=404)

        filename = f"Resume_{app.applicant.first_name}_{app.applicant.last_name}.pdf"
        response = FileResponse(open(file_path, 'rb'), content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        return response

    except AttributeError as e:
        return Response({'error': f'Model error: {str(e)}'}, status=404)
    except Exception as e:
        return Response({'error': f'Unexpected: {str(e)}'}, status=500)