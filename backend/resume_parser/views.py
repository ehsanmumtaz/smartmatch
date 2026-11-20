import os
import uuid
from django.conf import settings
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes, parser_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.response import Response

from .models import ResumeProfile, ExtractedSkill
from .serializers import (
    ResumeProfileSerializer,
    ResumeUploadSerializer,
    SkillsOnlySerializer,
)
from .nlp_pipeline import run_nlp_pipeline


# ─────────────────────────────────────────
# UPLOAD RESUME
# ─────────────────────────────────────────

@api_view(['POST'])
@permission_classes([IsAuthenticated])
@parser_classes([MultiPartParser, FormParser])
def upload_resume(request):
    """
    POST /api/resume/upload/
    Saves the file and returns IMMEDIATELY.
    NLP processing runs in background via Celery.
    Frontend polls /api/resume/status/ every 3 seconds.
    """
    if request.user.role != 'job_seeker':
        return Response(
            {'error': 'Only job seekers can upload resumes.'},
            status=status.HTTP_403_FORBIDDEN,
        )

    serializer = ResumeUploadSerializer(data=request.FILES)
    if not serializer.is_valid():
        return Response(
            {'errors': serializer.errors},
            status=status.HTTP_400_BAD_REQUEST,
        )

    uploaded_file = serializer.validated_data['resume']
    original_name = uploaded_file.name
    file_size_kb  = uploaded_file.size // 1024

    # Create or reset the resume profile
    resume_profile, _ = ResumeProfile.objects.get_or_create(user=request.user)
    resume_profile.processing_status = 'processing'
    resume_profile.original_filename = original_name
    resume_profile.file_size_kb      = file_size_kb
    resume_profile.error_message     = None
    resume_profile.save()

    # Save file to disk
    unique_name = f"{uuid.uuid4()}.pdf"
    resumes_dir = os.path.join(settings.MEDIA_ROOT, 'resumes')
    os.makedirs(resumes_dir, exist_ok=True)
    file_path = os.path.join(resumes_dir, unique_name)

    with open(file_path, 'wb+') as dest:
        for chunk in uploaded_file.chunks():
            dest.write(chunk)

    # Delete old resume file if it exists
    if resume_profile.resume_file:
        old_path = os.path.join(
            settings.MEDIA_ROOT,
            str(resume_profile.resume_file),
        )
        if os.path.exists(old_path):
            os.remove(old_path)

    resume_profile.resume_file = f"resumes/{unique_name}"
    resume_profile.save(update_fields=['resume_file'])

    # ── Queue background task ─────────────────────────────────
    # This returns instantly — NLP runs in Celery worker
    try:
        from resume_parser.tasks import process_resume_task
        process_resume_task.delay(resume_profile.pk)
        print(f"⚡ Resume task queued for {request.user.email}")
    except Exception as e:
        # Celery not running — fall back to synchronous processing
        print(f"⚠️ Celery unavailable, processing synchronously: {e}")
        from resume_parser.tasks import process_resume_task
        process_resume_task(resume_profile.pk)

    # ── Instant response ──────────────────────────────────────
    return Response(
        {
            'message':    'Resume uploaded. Processing in background...',
            'status':     'processing',
            'profile_id': resume_profile.pk,
        },
        status=status.HTTP_202_ACCEPTED,
    )
# ─────────────────────────────────────────
# GET RESUME PROFILE
# ─────────────────────────────────────────

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_resume_profile(request):
    """GET /api/resume/profile/"""
    try:
        profile    = ResumeProfile.objects.prefetch_related('skills').get(user=request.user)
        serializer = ResumeProfileSerializer(profile)
        return Response(serializer.data, status=status.HTTP_200_OK)
    except ResumeProfile.DoesNotExist:
        return Response(
            {'error': 'No resume found. Please upload your resume first.', 'has_resume': False},
            status=status.HTTP_404_NOT_FOUND,
        )


# ─────────────────────────────────────────
# GET SKILLS ONLY
# ─────────────────────────────────────────

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_skills(request):
    """GET /api/resume/skills/"""
    try:
        profile = ResumeProfile.objects.prefetch_related('skills').get(
            user=request.user,
            processing_status='completed',
        )
        skills = list(profile.skills.values_list('canonical_name', flat=True))
        return Response(
            {
                'skills':           skills,
                'count':            len(skills),
                'experience_level': profile.experience_level,
                'education_degree': profile.education_degree,
                'has_resume':       True,
            },
            status=status.HTTP_200_OK,
        )
    except ResumeProfile.DoesNotExist:
        return Response(
            {'skills': [], 'count': 0, 'has_resume': False, 'message': 'No processed resume found.'},
            status=status.HTTP_200_OK,
        )


# ─────────────────────────────────────────
# GET PROCESSING STATUS
# ─────────────────────────────────────────

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def resume_status(request):
    """GET /api/resume/status/"""
    try:
        profile = ResumeProfile.objects.get(user=request.user)
        return Response(
            {
                'status':       profile.processing_status,
                'has_resume':   True,
                'error':        profile.error_message,
                'skills_count': profile.skills.count(),
                'filename':     profile.original_filename,
                'updated_at':   profile.updated_at,
            },
            status=status.HTTP_200_OK,
        )
    except ResumeProfile.DoesNotExist:
        return Response({'status': 'none', 'has_resume': False}, status=status.HTTP_200_OK)


# ─────────────────────────────────────────
# DELETE RESUME
# ─────────────────────────────────────────

@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def delete_resume(request):
    """DELETE /api/resume/delete/"""
    try:
        profile = ResumeProfile.objects.get(user=request.user)
        if profile.resume_file:
            file_path = os.path.join(settings.MEDIA_ROOT, str(profile.resume_file))
            if os.path.exists(file_path):
                os.remove(file_path)
        profile.delete()
        return Response(
            {'message': 'Resume deleted successfully. You can upload a new one.'},
            status=status.HTTP_200_OK,
        )
    except ResumeProfile.DoesNotExist:
        return Response({'error': 'No resume found to delete.'}, status=status.HTTP_404_NOT_FOUND)