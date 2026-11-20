from rest_framework import serializers
from .models import JobListing, Application
from users.serializers import UserSerializer


# ─────────────────────────────────────────
# JOB LISTING SERIALIZERS
# ─────────────────────────────────────────

class JobListingSerializer(serializers.ModelSerializer):
    """
    Full job listing serializer — used for reading job details.
    Includes computed fields like applications_count and employer info.
    """
    employer_name  = serializers.SerializerMethodField()
    employer_email = serializers.SerializerMethodField()
    applications_count = serializers.SerializerMethodField()
    is_saved   = serializers.SerializerMethodField()
    is_applied = serializers.SerializerMethodField()

    class Meta:
        model  = JobListing
        fields = [
            'id',
            'employer',
            'employer_name',
            'employer_email',
            'title',
            'company',
            'location',
            'job_type',
            'experience_level',
            'salary_range',
            'description',
            'required_skills',
            'status',
            'source',
            'external_url',
            'embedding_status',
            'applications_count',
            'is_saved',
            'is_applied',
            'created_at',
            'updated_at',
        ]
        read_only_fields = [
            'id',
            'employer',
            'source',
            'external_url',
            'embedding_status',
            'created_at',
            'updated_at',
        ]

    def get_employer_name(self, obj):
        if obj.employer:
            return obj.employer.full_name
        return obj.company or None

    def get_employer_email(self, obj):
        if obj.employer:
            return obj.employer.email
        return None

    def get_applications_count(self, obj):
        return obj.applications.filter(
            status__in=['applied', 'shortlisted', 'interviewing', 'offered']
        ).count()

    def get_is_saved(self, obj):
        """Check if the requesting user has saved this job."""
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            return False
        return obj.applications.filter(
            applicant=request.user,
            status='saved'
        ).exists()

    def get_is_applied(self, obj):
        """Check if the requesting user has applied to this job."""
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            return False
        return obj.applications.filter(
            applicant=request.user,
            status__in=['applied', 'shortlisted', 'interviewing', 'offered', 'rejected']
        ).exists()


class JobListingCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating and updating job listings.
    Validates all required fields.
    """

    class Meta:
        model  = JobListing
        fields = [
            'title',
            'company',
            'location',
            'job_type',
            'experience_level',
            'salary_range',
            'description',
            'required_skills',
        ]
        extra_kwargs = {
            'company':       {'required': False, 'allow_blank': True},
            'location':      {'required': False, 'allow_blank': True},
            'salary_range':  {'required': False, 'allow_blank': True, 'allow_null': True},
            'required_skills': {'required': False},
        }

    def validate_title(self, value):
        if len(value.strip()) < 5:
            raise serializers.ValidationError(
                'Job title must be at least 5 characters.'
            )
        return value.strip()

    def validate_description(self, value):
        if len(value.strip()) < 100:
            raise serializers.ValidationError(
                'Job description must be at least 100 characters.'
            )
        return value.strip()

    def validate_required_skills(self, value):
        if not isinstance(value, list):
            raise serializers.ValidationError(
                'Required skills must be a list.'
            )
        # Clean each skill
        cleaned = [s.strip() for s in value if isinstance(s, str) and s.strip()]
        return cleaned

    def validate_job_type(self, value):
        valid = ['full_time', 'part_time', 'contract', 'internship', 'remote', 'hybrid']
        if value not in valid:
            raise serializers.ValidationError(
                f'Job type must be one of: {", ".join(valid)}'
            )
        return value

    def validate_experience_level(self, value):
        valid = ['entry', 'mid', 'senior', 'lead']
        if value not in valid:
            raise serializers.ValidationError(
                f'Experience level must be one of: {", ".join(valid)}'
            )
        return value


class JobListingSummarySerializer(serializers.ModelSerializer):
    """
    Lighter serializer for listing views — excludes heavy fields.
    Used when returning lists of many jobs.
    """
    employer_name      = serializers.SerializerMethodField()
    applications_count = serializers.SerializerMethodField()

    class Meta:
        model  = JobListing
        fields = [
            'id',
            'employer_name',
            'title',
            'company',
            'location',
            'job_type',
            'experience_level',
            'salary_range',
            'required_skills',
            'status',
            'source',
            'applications_count',
            'created_at',
        ]

    def get_employer_name(self, obj):
        if obj.employer:
            return obj.employer.full_name
        return obj.company or None

    def get_applications_count(self, obj):
        return obj.applications.filter(
            status__in=['applied', 'shortlisted', 'interviewing', 'offered']
        ).count()


# ─────────────────────────────────────────
# APPLICATION SERIALIZERS
# ─────────────────────────────────────────

class ApplicationSerializer(serializers.ModelSerializer):
    """Full application — used by seeker to see their own applications."""
    job_details       = JobListingSummarySerializer(source='job', read_only=True)
    applicant_details = UserSerializer(source='applicant', read_only=True)

    class Meta:
        model  = Application
        fields = [
            'id',
            'job',
            'job_details',
            'applicant',
            'applicant_details',
            'status',
            'match_score',
            'semantic_score',
            'skill_coverage',
            'shap_explanation',
            'applied_at',
            'updated_at',
        ]
        read_only_fields = [
            'id',
            'applicant',
            'match_score',
            'semantic_score',
            'skill_coverage',
            'shap_explanation',
            'applied_at',
            'updated_at',
        ]


class CandidateSerializer(serializers.ModelSerializer):
    """
    Candidate view — used by employer to see who applied to their job.
    Includes applicant details and match score.
    """
    applicant_details = UserSerializer(source='applicant', read_only=True)
    job_title         = serializers.CharField(source='job.title', read_only=True)

    class Meta:
        model  = Application
        fields = [
            'id',
            'job',
            'job_title',
            'applicant',
            'applicant_details',
            'status',
            'match_score',
            'semantic_score',
            'skill_coverage',
            'shap_values',
            'shap_explanation',
            'applied_at',
            'updated_at',
        ]
        read_only_fields = [
            'id',
            'job',
            'applicant',
            'match_score',
            'semantic_score',
            'skill_coverage',
            'shap_values',
            'shap_explanation',
            'applied_at',
        ]