from rest_framework import serializers
from .models import ITRole, RoleSkill, LearningResource, UserRoadmap, SkillProgress


class LearningResourceSerializer(serializers.ModelSerializer):
    class Meta:
        model  = LearningResource
        fields = ['id', 'title', 'platform', 'url', 'duration_estimate', 'is_free']


class RoleSkillSerializer(serializers.ModelSerializer):
    resources = LearningResourceSerializer(many=True, read_only=True)

    class Meta:
        model  = RoleSkill
        fields = [
            'id', 'skill_name', 'canonical_name',
            'skill_level', 'importance_score', 'display_order', 'resources',
        ]


class ITRoleSerializer(serializers.ModelSerializer):
    skills_count = serializers.SerializerMethodField()

    class Meta:
        model  = ITRole
        fields = [
            'id', 'name', 'slug', 'description',
            'category', 'icon', 'roadmap_url',
            'display_order', 'skills_count',
        ]

    def get_skills_count(self, obj):
        return obj.required_skills.count()


class SkillProgressSerializer(serializers.ModelSerializer):
    skill_name        = serializers.CharField(source='role_skill.skill_name', read_only=True)
    importance_score  = serializers.FloatField(source='role_skill.importance_score', read_only=True)
    skill_level       = serializers.CharField(source='role_skill.skill_level', read_only=True)
    resources         = LearningResourceSerializer(
        source='role_skill.resources', many=True, read_only=True,
    )

    class Meta:
        model  = SkillProgress
        fields = [
            'id', 'role_skill', 'skill_name', 'skill_level',
            'importance_score', 'coverage_score', 'priority_score',
            'status', 'resources',
        ]