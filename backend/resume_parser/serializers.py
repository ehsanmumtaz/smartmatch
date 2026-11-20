from rest_framework import serializers
from .models import ResumeProfile, ExtractedSkill


class ExtractedSkillSerializer(serializers.ModelSerializer):
    class Meta:
        model  = ExtractedSkill
        fields = [
            'id',
            'skill_name',
            'canonical_name',
            'confidence',
            'source_section',
        ]


class ResumeProfileSerializer(serializers.ModelSerializer):
    skills       = ExtractedSkillSerializer(many=True, read_only=True)
    skills_count = serializers.SerializerMethodField()
    user_email   = serializers.CharField(source='user.email', read_only=True)

    class Meta:
        model  = ResumeProfile
        fields = [
            'id',
            'user_email',
            'original_filename',
            'file_size_kb',
            'experience_level',
            'education_degree',
            'total_years_experience',
            'processing_status',
            'error_message',
            'skills',
            'skills_count',
            'created_at',
            'updated_at',
        ]

    def get_skills_count(self, obj):
        return obj.skills.count()


class ResumeUploadSerializer(serializers.Serializer):
    resume = serializers.FileField()

    def validate_resume(self, value):
        # Check extension
        name = value.name.lower()
        if not name.endswith('.pdf'):
            raise serializers.ValidationError(
                'Only PDF files are accepted. '
                'Please export your resume as a PDF from Word or Google Docs.'
            )
        # Check size (5MB max)
        if value.size > 5 * 1024 * 1024:
            raise serializers.ValidationError(
                'File size must not exceed 5MB. '
                'Please compress your PDF and try again.'
            )
        return value


class SkillsOnlySerializer(serializers.ModelSerializer):
    """Lightweight serializer — returns just the skills list."""
    skills = serializers.SerializerMethodField()

    class Meta:
        model  = ResumeProfile
        fields = [
            'skills',
            'experience_level',
            'education_degree',
            'processing_status',
            'updated_at',
        ]

    def get_skills(self, obj):
        return list(
            obj.skills.values_list('canonical_name', flat=True)
        )