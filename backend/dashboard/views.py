from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.utils import timezone
from datetime import timedelta

from jobs.models import JobListing, Application
from resume_parser.models import ResumeProfile
from matching.models import MatchResult
from users.serializers import UserSerializer
from .models import Notification
from .serializers import NotificationSerializer
from users.models import CustomUser


# ─────────────────────────────────────────
# SEEKER DASHBOARD
# ─────────────────────────────────────────

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def seeker_dashboard(request):
    """
    GET /api/dashboard/seeker/
    Returns everything the seeker dashboard needs in one API call.

    Includes:
    - User profile
    - Resume status and extracted skills
    - Application statistics
    - Recent applications (last 5)
    - Saved jobs (last 5)
    - Unread notification count
    """
    if request.user.role != 'job_seeker':
        return Response(
            {'error': 'Only job seekers can access this dashboard.'},
            status=status.HTTP_403_FORBIDDEN,
        )

    user = request.user
    data = {}

    # ── User Profile ──────────────────────
    data['user'] = UserSerializer(user).data

    # ── Resume Status ─────────────────────
    try:
        resume = ResumeProfile.objects.prefetch_related('skills').get(
            user=user,
        )
        skills = list(
            resume.skills.values_list('canonical_name', flat=True)
        )
        data['resume'] = {
            'has_resume':        True,
            'status':            resume.processing_status,
            'filename':          resume.original_filename,
            'experience_level':  resume.experience_level,
            'education_degree':  resume.education_degree,
            'skills':            skills,
            'skills_count':      len(skills),
            'updated_at':        resume.updated_at.strftime('%Y-%m-%d'),
        }
    except ResumeProfile.DoesNotExist:
        data['resume'] = {
            'has_resume':   False,
            'status':       'none',
            'skills':       [],
            'skills_count': 0,
        }

    # ── Application Statistics ────────────
    all_apps = Application.objects.filter(applicant=user)
    data['stats'] = {
        'total_applied':     all_apps.filter(status='applied').count(),
        'total_saved':       all_apps.filter(status='saved').count(),
        'total_shortlisted': all_apps.filter(status='shortlisted').count(),
        'total_interviewing':all_apps.filter(status='interviewing').count(),
        'total_rejected':    all_apps.filter(status='rejected').count(),
        'total_offered':     all_apps.filter(status='offered').count(),
    }

    # ── Profile Strength ──────────────────
    # Computed from profile completeness
    strength = 20  # base for having an account
    if user.first_name and user.last_name:
        strength += 10
    if user.phone:
        strength += 5
    if user.location:
        strength += 5
    if user.linkedin_url:
        strength += 5
    if user.summary:
        strength += 5
    if data['resume']['has_resume']:
        strength += 20
    skills_count = data['resume']['skills_count']
    if skills_count >= 5:
        strength += 15
    if skills_count >= 10:
        strength += 10
    if data['stats']['total_applied'] > 0:
        strength += 5

    data['profile_strength'] = min(strength, 100)

    # ── Recent Applications (last 5) ──────
    recent_apps = (
        Application.objects
        .filter(applicant=user, status__in=['applied', 'shortlisted', 'interviewing', 'offered', 'rejected'])
        .select_related('job', 'job__employer')
        .order_by('-applied_at')[:5]
    )

    data['recent_applications'] = [
        {
            'application_id': app.pk,
            'job_id':         app.job.pk,
            'job_title':      app.job.title,
            'company':        app.job.company,
            'location':       app.job.location,
            'job_type':       app.job.job_type,
            'status':         app.status,
            'match_score':    app.match_score,
            'applied_at':     app.applied_at.strftime('%Y-%m-%d'),
        }
        for app in recent_apps
    ]

    # ── Saved Jobs (last 5) ───────────────
    saved_jobs = (
        Application.objects
        .filter(applicant=user, status='saved')
        .select_related('job')
        .order_by('-applied_at')[:5]
    )

    data['saved_jobs'] = [
        {
            'application_id': app.pk,
            'job_id':         app.job.pk,
            'job_title':      app.job.title,
            'company':        app.job.company,
            'location':       app.job.location,
            'job_type':       app.job.job_type,
            'salary_range':   app.job.salary_range or 'Competitive',
        }
        for app in saved_jobs
    ]

    # ── Top Match Preview (top 3) ─────────
    top_matches = (
        MatchResult.objects
        .filter(user=user)
        .select_related('job')
        .order_by('-match_score')[:3]
    )

    data['top_matches_preview'] = [
        {
            'job_id':      m.job.pk,
            'job_title':   m.job.title,
            'company':     m.job.company,
            'match_score': m.match_score,
            'score_color': (
                'green' if m.match_score >= 70
                else 'amber' if m.match_score >= 40
                else 'red'
            ),
            'explanation': m.explanation,
        }
        for m in top_matches
    ]

    # ── Unread Notifications ──────────────
    data['unread_notifications'] = Notification.objects.filter(
        user=user,
        is_read=False,
    ).count()

    return Response(data, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def seeker_stats(request):
    """
    GET /api/dashboard/seeker/stats/
    Lightweight — just the counts.
    Called for quick refresh without reloading full dashboard.
    """
    if request.user.role != 'job_seeker':
        return Response(
            {'error': 'Only job seekers can access this.'},
            status=status.HTTP_403_FORBIDDEN,
        )

    apps = Application.objects.filter(applicant=request.user)

    return Response(
        {
            'applied':      apps.filter(status='applied').count(),
            'saved':        apps.filter(status='saved').count(),
            'shortlisted':  apps.filter(status='shortlisted').count(),
            'interviewing': apps.filter(status='interviewing').count(),
            'rejected':     apps.filter(status='rejected').count(),
            'offered':      apps.filter(status='offered').count(),
            'unread_notifications': Notification.objects.filter(
                user=request.user, is_read=False
            ).count(),
        },
        status=status.HTTP_200_OK,
    )


# ─────────────────────────────────────────
# EMPLOYER DASHBOARD
# ─────────────────────────────────────────

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def employer_dashboard(request):
    """
    GET /api/dashboard/employer/
    Returns everything the employer dashboard needs in one API call.

    Includes:
    - User profile
    - Job statistics
    - All jobs with application counts
    - Recent applicants (last 10)
    - Weekly application trend (last 7 days)
    - Top candidates by match score
    - Unread notification count
    """
    if request.user.role != 'employer':
        return Response(
            {'error': 'Only employers can access this dashboard.'},
            status=status.HTTP_403_FORBIDDEN,
        )

    user = request.user
    data = {}

    # ── User Profile ──────────────────────
    data['user'] = UserSerializer(user).data

    # ── Job Statistics ────────────────────
    all_jobs   = JobListing.objects.filter(employer=user)
    active     = all_jobs.filter(status='active')
    all_apps   = Application.objects.filter(
        job__employer=user,
        status__in=['applied', 'shortlisted', 'interviewing', 'offered', 'rejected'],
    )

    week_ago     = timezone.now() - timedelta(days=7)
    weekly_apps  = all_apps.filter(applied_at__gte=week_ago).count()

    data['stats'] = {
        'total_jobs':             all_jobs.count(),
        'active_jobs':            active.count(),
        'paused_jobs':            all_jobs.filter(status='paused').count(),
        'closed_jobs':            all_jobs.filter(status='closed').count(),
        'total_applications':     all_apps.count(),
        'applications_this_week': weekly_apps,
        'shortlisted':            all_apps.filter(status='shortlisted').count(),
        'interviewing':           all_apps.filter(status='interviewing').count(),
        'offered':                all_apps.filter(status='offered').count(),
    }

    # ── Jobs List with Per-Job Counts ─────
    jobs_data = []
    for job in all_jobs.order_by('-created_at'):
        job_apps = Application.objects.filter(
            job=job,
            status__in=['applied', 'shortlisted', 'interviewing', 'offered'],
        )
        jobs_data.append({
            'id':                 job.pk,
            'title':              job.title,
            'company':            job.company,
            'location':           job.location,
            'job_type':           job.job_type,
            'experience_level':   job.experience_level,
            'salary_range':       job.salary_range or 'Competitive',
            'status':             job.status,
            'required_skills':    job.required_skills,
            'applications_count': job_apps.count(),
            'shortlisted_count':  job_apps.filter(status='shortlisted').count(),
            'created_at':         job.created_at.strftime('%Y-%m-%d'),
            'embedding_status':   job.embedding_status,
        })

    data['jobs'] = jobs_data

    # ── Recent Applicants (last 10) ───────
    recent_applicants = (
        Application.objects
        .filter(
            job__employer=user,
            status__in=['applied', 'shortlisted'],
        )
        .select_related('job', 'applicant')
        .order_by('-applied_at')[:10]
    )

    data['recent_applicants'] = [
        {
            'application_id':  app.pk,
            'job_id':          app.job.pk,
            'job_title':       app.job.title,
            'applicant_name':  app.applicant.full_name,
            'applicant_email': app.applicant.email,
            'status':          app.status,
            'match_score':     app.match_score,
            'score_color': (
                'green' if app.match_score and app.match_score >= 70
                else 'amber' if app.match_score and app.match_score >= 40
                else 'red' if app.match_score
                else 'grey'
            ),
            'applied_at':      app.applied_at.strftime('%Y-%m-%d'),
        }
        for app in recent_applicants
    ]

    # ── Weekly Application Trend ──────────
    # Applications per day for the last 7 days
    trend = []
    for i in range(6, -1, -1):
        day       = timezone.now() - timedelta(days=i)
        day_start = day.replace(hour=0, minute=0, second=0, microsecond=0)
        day_end   = day.replace(hour=23, minute=59, second=59, microsecond=999999)
        count     = all_apps.filter(
            applied_at__range=(day_start, day_end)
        ).count()
        trend.append({
            'date':  day.strftime('%b %d'),
            'count': count,
        })

    data['weekly_trend'] = trend

    # ── Top Candidates (highest match score) ─
    top_candidates = (
        Application.objects
        .filter(
            job__employer=user,
            match_score__isnull=False,
            status__in=['applied', 'shortlisted', 'interviewing'],
        )
        .select_related('job', 'applicant')
        .order_by('-match_score')[:5]
    )

    data['top_candidates'] = [
        {
            'application_id':  app.pk,
            'job_title':       app.job.title,
            'applicant_name':  app.applicant.full_name,
            'match_score':     app.match_score,
            'status':          app.status,
        }
        for app in top_candidates
    ]

    # ── Unread Notifications ──────────────
    data['unread_notifications'] = Notification.objects.filter(
        user=user,
        is_read=False,
    ).count()

    return Response(data, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def employer_stats(request):
    """
    GET /api/dashboard/employer/stats/
    Lightweight — just the counts for quick refresh.
    """
    if request.user.role != 'employer':
        return Response(
            {'error': 'Only employers can access this.'},
            status=status.HTTP_403_FORBIDDEN,
        )

    week_ago = timezone.now() - timedelta(days=7)
    all_jobs = JobListing.objects.filter(employer=request.user)
    all_apps = Application.objects.filter(
        job__employer=request.user,
        status__in=['applied', 'shortlisted', 'interviewing', 'offered', 'rejected'],
    )

    return Response(
        {
            'active_jobs':            all_jobs.filter(status='active').count(),
            'total_applications':     all_apps.count(),
            'applications_this_week': all_apps.filter(applied_at__gte=week_ago).count(),
            'shortlisted':            all_apps.filter(status='shortlisted').count(),
            'unread_notifications':   Notification.objects.filter(
                user=request.user, is_read=False
            ).count(),
        },
        status=status.HTTP_200_OK,
    )


# ─────────────────────────────────────────
# SEEKER FULL APPLICATIONS LIST
# ─────────────────────────────────────────

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def seeker_applications(request):
    """
    GET /api/dashboard/applications/
    Full paginated application list for a seeker.
    Supports ?status= filter and ?sort= ordering.
    """
    if request.user.role != 'job_seeker':
        return Response(
            {'error': 'Only job seekers can access this.'},
            status=status.HTTP_403_FORBIDDEN,
        )

    apps = (
        Application.objects
        .filter(applicant=request.user)
        .select_related('job', 'job__employer')
        .order_by('-applied_at')
    )

    # Filter by status
    status_filter = request.query_params.get('status', '').strip()
    if status_filter:
        apps = apps.filter(status=status_filter)

    # Sort
    sort = request.query_params.get('sort', '-applied_at')
    valid_sorts = [
        '-applied_at', 'applied_at',
        '-match_score', 'match_score',
    ]
    if sort in valid_sorts:
        apps = apps.order_by(sort)

    data = [
        {
            'application_id':  app.pk,
            'status':          app.status,
            'match_score':     app.match_score,
            'semantic_score':  app.semantic_score,
            'skill_coverage':  app.skill_coverage,
            'shap_explanation': app.shap_explanation,
            'applied_at':      app.applied_at.strftime('%Y-%m-%d'),
            'updated_at':      app.updated_at.strftime('%Y-%m-%d'),
            'job': {
                'id':               app.job.pk,
                'title':            app.job.title,
                'company':          app.job.company,
                'location':         app.job.location,
                'job_type':         app.job.job_type,
                'experience_level': app.job.experience_level,
                'salary_range':     app.job.salary_range or 'Competitive',
                'required_skills':  app.job.required_skills,
                'job_status':       app.job.status,
            },
        }
        for app in apps
    ]

    return Response(
        {
            'count':   len(data),
            'results': data,
        },
        status=status.HTTP_200_OK,
    )


# ─────────────────────────────────────────
# NOTIFICATIONS
# ─────────────────────────────────────────

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_notifications(request):
    """
    GET /api/dashboard/notifications/
    Returns user's notifications. Supports ?unread_only=true.
    """
    notifications = Notification.objects.filter(
        user=request.user,
    ).order_by('-created_at')

    unread_only = request.query_params.get('unread_only', '').lower()
    if unread_only == 'true':
        notifications = notifications.filter(is_read=False)

    # Limit to last 50
    notifications = notifications[:50]

    serializer = NotificationSerializer(notifications, many=True)

    return Response(
        {
            'count':  notifications.count(),
            'unread': Notification.objects.filter(
                user=request.user, is_read=False
            ).count(),
            'results': serializer.data,
        },
        status=status.HTTP_200_OK,
    )


@api_view(['PATCH'])
@permission_classes([IsAuthenticated])
def mark_notification_read(request, pk):
    """
    PATCH /api/dashboard/notifications/<id>/read/
    Mark a single notification as read.
    """
    try:
        notification = Notification.objects.get(
            pk=pk,
            user=request.user,
        )
    except Notification.DoesNotExist:
        return Response(
            {'error': 'Notification not found.'},
            status=status.HTTP_404_NOT_FOUND,
        )

    notification.is_read = True
    notification.save(update_fields=['is_read'])

    return Response(
        {'message': 'Notification marked as read.'},
        status=status.HTTP_200_OK,
    )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def mark_all_notifications_read(request):
    """
    POST /api/dashboard/notifications/read-all/
    Mark ALL notifications as read for the current user.
    """
    updated = Notification.objects.filter(
        user=request.user,
        is_read=False,
    ).update(is_read=True)

    return Response(
        {
            'message': f'{updated} notifications marked as read.',
            'updated': updated,
        },
        status=status.HTTP_200_OK,
    )


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def delete_notification(request, pk):
    """
    DELETE /api/dashboard/notifications/<id>/
    Delete a single notification.
    """
    try:
        notification = Notification.objects.get(
            pk=pk,
            user=request.user,
        )
    except Notification.DoesNotExist:
        return Response(
            {'error': 'Notification not found.'},
            status=status.HTTP_404_NOT_FOUND,
        )

    notification.delete()

    return Response(
        {'message': 'Notification deleted.'},
        status=status.HTTP_200_OK,
    )

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def admin_system_stats(request):
    if not (request.user.role == 'admin' or request.user.is_staff):
        return Response({'error': 'Admin only.'}, status=403)

    now      = timezone.now()
    week_ago = now - timedelta(days=7)
    month_ago= now - timedelta(days=30)

    return Response({
        'users': {
            'total':      CustomUser.objects.count(),
            'seekers':    CustomUser.objects.filter(role='job_seeker').count(),
            'employers':  CustomUser.objects.filter(role='employer').count(),
            'new_this_week': CustomUser.objects.filter(created_at__gte=week_ago).count(),
        },
        'jobs': {
            'total':      JobListing.objects.count(),
            'active':     JobListing.objects.filter(status='active').count(),
            'pending':    JobListing.objects.filter(status='pending').count(),
            'by_source': {
                'employer':  JobListing.objects.filter(source='employer').count(),
                'rozee':     JobListing.objects.filter(source='rozee').count(),
                'mustakbil': JobListing.objects.filter(source='mustakbil').count(),
                'kaggle':    JobListing.objects.filter(source='kaggle').count(),
            },
        },
        'applications': {
            'total':       Application.objects.count(),
            'this_week':   Application.objects.filter(applied_at__gte=week_ago).count(),
            'this_month':  Application.objects.filter(applied_at__gte=month_ago).count(),
        },
        'resumes': {
            'total':       ResumeProfile.objects.count(),
            'completed':   ResumeProfile.objects.filter(processing_status='completed').count(),
            'processing':  ResumeProfile.objects.filter(processing_status='processing').count(),
            'failed':      ResumeProfile.objects.filter(processing_status='failed').count(),
        },
        'matching': {
            'total_cached': MatchResult.objects.count(),
            'embeddings_pending':   JobListing.objects.filter(embedding_status='pending').count(),
            'embeddings_completed': JobListing.objects.filter(embedding_status='completed').count(),
        },
    })

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def mark_all_notifications_read(request):
    from .models import Notification
    Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
    return Response({'message': 'All notifications marked as read.'})