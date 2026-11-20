import os
import uuid
from django.conf import settings
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import CVProfile, GeneratedCV
from .serializers import CVProfileSerializer, GeneratedCVSerializer
from .pdf_generator import generate_pdf


@api_view(['GET', 'PUT'])
@permission_classes([IsAuthenticated])
def cv_profile(request):
    """
    GET /api/cv/profile/ → Get saved CV profile data
    PUT /api/cv/profile/ → Save CV profile data
    """
    if request.user.role != 'job_seeker':
        return Response(
            {'error': 'Only job seekers can use the CV builder.'},
            status=status.HTTP_403_FORBIDDEN,
        )

    profile, _ = CVProfile.objects.get_or_create(user=request.user)

    if request.method == 'GET':
        serializer = CVProfileSerializer(profile)
        return Response(serializer.data, status=status.HTTP_200_OK)

    # PUT — save profile data
    serializer = CVProfileSerializer(profile, data=request.data, partial=True)
    if not serializer.is_valid():
        return Response({'errors': serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

    serializer.save()
    return Response({
        'message': 'CV profile saved.',
        'profile': serializer.data,
    }, status=status.HTTP_200_OK)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def generate_cv(request):
    """
    POST /api/cv/generate/
    Body: { template: 'classic'|'modern'|'minimal', profile_data: {...} }

    1. Save profile data
    2. Generate PDF with ReportLab
    3. Save PDF to media/generated_cvs/
    4. Trigger NLP pipeline on the PDF
    5. Return download URL
    """
    if request.user.role != 'job_seeker':
        return Response(
            {'error': 'Only job seekers can use the CV builder.'},
            status=status.HTTP_403_FORBIDDEN,
        )

    template     = request.data.get('template', 'classic')
    profile_data = request.data.get('profile_data', {})

    if not profile_data:
        return Response(
            {'error': 'profile_data is required.'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    valid_templates = ['classic', 'modern', 'minimal']
    if template not in valid_templates:
        return Response(
            {'error': f'Template must be one of: {", ".join(valid_templates)}'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    # Save CV profile to database
    cv_profile_obj, _ = CVProfile.objects.get_or_create(user=request.user)
    profile_serializer = CVProfileSerializer(cv_profile_obj, data=profile_data, partial=True)
    if profile_serializer.is_valid():
        profile_serializer.save()

    # Generate PDF
    try:
        pdf_bytes = generate_pdf(profile_data, template)
    except Exception as e:
        return Response(
            {'error': f'PDF generation failed: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    # Save PDF to disk
    filename    = f"{uuid.uuid4()}.pdf"
    cv_dir      = os.path.join(settings.MEDIA_ROOT, 'generated_cvs')
    os.makedirs(cv_dir, exist_ok=True)
    file_path   = os.path.join(cv_dir, filename)
    relative    = f"generated_cvs/{filename}"

    with open(file_path, 'wb') as f:
        f.write(pdf_bytes)

    file_size_kb = len(pdf_bytes) // 1024

    # Save GeneratedCV record
    generated = GeneratedCV.objects.create(
        user=request.user,
        cv_profile=cv_profile_obj,
        template_name=template,
        pdf_file=relative,
        file_size_kb=file_size_kb,
    )

    # Auto-submit to NLP pipeline
    # The CV PDF becomes the user's resume
    try:
        from resume_parser.models import ResumeProfile, ExtractedSkill
        from resume_parser.nlp_pipeline import run_nlp_pipeline

        name = profile_data.get('full_name', request.user.email).replace(' ', '_')
        resume_profile, _ = ResumeProfile.objects.get_or_create(user=request.user)
        resume_profile.processing_status = 'processing'
        resume_profile.original_filename = f"{name}_CV.pdf"
        resume_profile.resume_file       = relative
        resume_profile.error_message     = None
        resume_profile.save()

        result = run_nlp_pipeline(file_path)

        if result['success']:
            sections = result['sections']
            resume_profile.raw_text          = result['raw_text']
            resume_profile.skills_text       = sections.get('skills', '')
            resume_profile.experience_text   = sections.get('experience', '')
            resume_profile.education_text    = sections.get('education', '')
            resume_profile.projects_text     = sections.get('projects', '')
            resume_profile.summary_text      = sections.get('summary', '')
            resume_profile.experience_level  = result['experience_level']
            resume_profile.education_degree  = result['education_degree']
            resume_profile.processing_status = 'completed'
            resume_profile.save()

            ExtractedSkill.objects.filter(resume_profile=resume_profile).delete()
            skills_to_create = [
                ExtractedSkill(
                    resume_profile=resume_profile,
                    skill_name=s['skill_name'],
                    canonical_name=s['canonical_name'],
                    confidence=s['confidence'],
                    source_section=s['source_section'],
                )
                for s in result['skills']
            ]
            ExtractedSkill.objects.bulk_create(skills_to_create)

            pipeline_status = 'completed'
            skills_extracted = len(skills_to_create)
        else:
            resume_profile.processing_status = 'failed'
            resume_profile.error_message     = result.get('error', 'Unknown error')
            resume_profile.save()
            pipeline_status  = 'failed'
            skills_extracted = 0

    except Exception as e:
        print(f"CV NLP pipeline error: {e}")
        pipeline_status  = 'error'
        skills_extracted = 0

    download_url = f"{settings.MEDIA_URL}{relative}"

    return Response({
        'message':         'CV generated successfully!',
        'template':        template,
        'file_size_kb':    file_size_kb,
        'download_url':    download_url,
        'pipeline_status': pipeline_status,
        'skills_extracted': skills_extracted,
        'cv_id':           generated.pk,
    }, status=status.HTTP_201_CREATED)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def cv_templates(request):
    """GET /api/cv/templates/ — List available CV templates."""
    templates = [
        {
            'id':          'classic',
            'name':        'Classic',
            'description': 'Traditional professional format with a dark navy header. Best for corporate roles.',
            'colors':      {'primary': '#1E3A5F', 'accent': '#2563EB'},
        },
        {
            'id':          'modern',
            'name':        'Modern',
            'description': 'Contemporary design with purple accents. Great for tech and startup roles.',
            'colors':      {'primary': '#7C3AED', 'accent': '#7C3AED'},
        },
        {
            'id':          'minimal',
            'name':        'Minimal',
            'description': 'Clean, light design with maximum readability. Works for any industry.',
            'colors':      {'primary': '#111827', 'accent': '#374151'},
        },
    ]
    return Response({'templates': templates}, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_generated_cvs(request):
    """GET /api/cv/history/ — List user's generated CVs."""
    if request.user.role != 'job_seeker':
        return Response({'error': 'Only job seekers can access CV history.'}, status=403)

    cvs = GeneratedCV.objects.filter(user=request.user).order_by('-created_at')[:10]
    serializer = GeneratedCVSerializer(cvs, many=True)
    return Response({'cvs': serializer.data}, status=status.HTTP_200_OK)