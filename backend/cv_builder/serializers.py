from rest_framework import serializers
from .models import CVProfile, GeneratedCV


class CVProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model  = CVProfile
        fields = [
            'id',
            'full_name',
            'email',
            'phone',
            'location',
            'linkedin_url',
            'github_url',
            'summary',
            'education',
            'experience',
            'skills',
            'projects',
            'certifications',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class GeneratedCVSerializer(serializers.ModelSerializer):
    class Meta:
        model  = GeneratedCV
        fields = ['id', 'template_name', 'file_size_kb', 'created_at']
        read_only_fields = fields


class CVGenerateSerializer(serializers.Serializer):
    template = serializers.ChoiceField(
        choices=['classic', 'modern', 'minimal'],
        default='classic',
    )
    profile_data = CVProfileSerializer()