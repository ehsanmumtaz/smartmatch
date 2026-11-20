from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import ITRole, RoleSkill, LearningResource, UserRoadmap, SkillProgress
from .serializers import ITRoleSerializer


# ─────────────────────────────────────────
# HELPER: SBERT skill gap
# ─────────────────────────────────────────

def compute_gap(user_skills: list, role: ITRole) -> list:
    from django.conf import settings
    COVERED = getattr(settings, 'ROADMAP_COVERED_THRESHOLD', 0.80)
    PARTIAL = getattr(settings, 'ROADMAP_PARTIAL_THRESHOLD', 0.50)
    role_skills = list(role.required_skills.prefetch_related('resources').order_by('learning_phase', '-importance_score'))

    if not role_skills:
        return []

    def build_result(rs, coverage, priority, status='not_started'):
        return {
            'role_skill_id':    rs.pk,
            'skill_name':       rs.skill_name,
            'canonical_name':   rs.canonical_name,
            'skill_level':      rs.skill_level,
            'learning_phase':   rs.learning_phase,
            'phase_name':       rs.phase_name,
            'importance_score': float(rs.importance_score),
            'estimated_hours':  float(rs.estimated_hours),
            'coverage_score':   round(coverage, 3),
            'priority_score':   round(priority, 3),
            'status':           status,
            'search_terms':     rs.search_terms or [],
            'skill_detail':     rs.skill_detail or {},
            'resources': [
                {
                    'id':                r.pk,
                    'title':             r.title,
                    'platform':          r.platform,
                    'url':               r.url,
                    'duration_estimate': r.duration_estimate,
                    'is_free':           r.is_free,
                    'rating':            r.rating,
                    'price_usd':         r.price_usd,
                    'instructor':        r.instructor,
                }
                for r in sorted(rs.resources.all(), key=lambda x: (not x.is_free, x.display_order))
            ],
        }

    if not user_skills:
        return [
            build_result(rs, 0.0, float(rs.importance_score))
            for rs in role_skills
        ]

    try:
        import numpy as np
        from matching.sbert_engine import sbert_model
        from sklearn.metrics.pairwise import cosine_similarity as sklearn_cosine

        user_embeds = sbert_model.encode(user_skills, convert_to_numpy=True)
        role_embeds = sbert_model.encode([rs.skill_name for rs in role_skills], convert_to_numpy=True)

        results = []
        for i, rs in enumerate(role_skills):
            sims     = sklearn_cosine(role_embeds[i].reshape(1, -1), user_embeds)[0]
            max_sim  = float(np.max(sims))
           # FR-33: Covered >= 0.80, Partial 0.50-0.80, Absent < 0.50
            if max_sim >= COVERED:
                coverage = max_sim          # fully covered
            elif max_sim >= PARTIAL:
                coverage = max_sim * 0.6    # partially covered
            else:
                coverage = max_sim * 0.2    # effectively absent
            priority = float(rs.importance_score) * (1.0 - coverage)
            results.append(build_result(rs, coverage, priority))

        results.sort(key=lambda x: (x['learning_phase'], -x['priority_score']))
        return results

    except Exception as e:
        print(f"SBERT gap error: {e}")
        results = []
        for rs in role_skills:
            covered  = any(rs.skill_name.lower() in s.lower() or s.lower() in rs.skill_name.lower() for s in user_skills)
            coverage = COVERED if covered else 0.0
            priority = float(rs.importance_score) * (1.0 - coverage)
            results.append(build_result(rs, coverage, priority))
        results.sort(key=lambda x: (x['learning_phase'], -x['priority_score']))
        return results


# ─────────────────────────────────────────
# LIST ROLES
# ─────────────────────────────────────────

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def list_roles(request):
    roles = ITRole.objects.filter(is_active=True).order_by('display_order', 'name')
    serializer = ITRoleSerializer(roles, many=True)
    return Response({'roles': serializer.data}, status=status.HTTP_200_OK)


# ─────────────────────────────────────────
# ROLE SKILL GAP + TIMELINE
# ─────────────────────────────────────────

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def role_skill_gap(request, pk):
    try:
        role = ITRole.objects.get(pk=pk, is_active=True)
    except ITRole.DoesNotExist:
        return Response({'error': 'Role not found.'}, status=status.HTTP_404_NOT_FOUND)

    user_skills = []
    try:
        from resume_parser.models import ResumeProfile
        profile = ResumeProfile.objects.prefetch_related('skills').get(
            user=request.user, processing_status='completed',
        )
        user_skills = list(profile.skills.values_list('canonical_name', flat=True))
    except Exception:
        pass

    gap_data = compute_gap(user_skills, role)
    total    = len(gap_data)
    from django.conf import settings as _s
    _COV = getattr(_s, 'ROADMAP_COVERED_THRESHOLD', 0.80)
    _PAR = getattr(_s, 'ROADMAP_PARTIAL_THRESHOLD', 0.50)
    covered  = sum(1 for g in gap_data if g['coverage_score'] >= _COV)
    partial  = sum(1 for g in gap_data if _PAR <= g['coverage_score'] < _COV)
    missing  = total - covered - partial

    # ── Timeline calculation ──────────────
    missing_hours  = sum(g['estimated_hours'] for g in gap_data if g['coverage_score'] < 0.70)
    partial_hours  = sum(g['estimated_hours'] * 0.5 for g in gap_data if 0.30 <= g['coverage_score'] < 0.70)
    total_hours    = missing_hours + partial_hours

    # Hours per phase
    phase_hours = {}
    for g in gap_data:
        ph = g['learning_phase']
        if g['coverage_score'] < 0.70:
            hours = g['estimated_hours'] if g['coverage_score'] < 0.30 else g['estimated_hours'] * 0.5
            phase_hours[ph] = phase_hours.get(ph, 0) + hours

    # ── Radar domains ─────────────────────
    domain_map = {
        'Programming':   ['Python', 'Java', 'JavaScript', 'TypeScript', 'C++', 'Go', 'Rust', 'PHP', 'Ruby', 'Swift', 'Kotlin', 'Dart', 'Solidity'],
        'Frameworks':    ['Django', 'Flask', 'FastAPI', 'React', 'Vue.js', 'Angular', 'Node.js', 'Spring Boot', 'Laravel', 'Express.js', 'Next.js', 'React Native', 'Flutter'],
        'Databases':     ['MySQL', 'PostgreSQL', 'MongoDB', 'Redis', 'SQLite', 'Cassandra', 'DynamoDB', 'Oracle DB', 'MS SQL Server', 'Firebase'],
        'DevOps/Cloud':  ['Docker', 'Kubernetes', 'AWS', 'Azure', 'Google Cloud', 'CI/CD', 'Jenkins', 'Terraform', 'Ansible', 'Linux', 'Bash'],
        'Tools/Process': ['Git', 'GitHub', 'Jira', 'Agile', 'Scrum', 'Pytest', 'Jest', 'Selenium', 'Postman', 'Figma', 'REST APIs', 'GraphQL'],
        'AI/Data':       ['Machine Learning', 'Deep Learning', 'TensorFlow', 'PyTorch', 'Scikit-learn', 'NLP', 'Computer Vision', 'Pandas', 'NumPy', 'Data Science'],
    }
    radar = {}
    for domain, domain_skills in domain_map.items():
        domain_gaps = [g for g in gap_data if g['canonical_name'] in domain_skills or g['skill_name'] in domain_skills]
        if domain_gaps:
            avg_cov = sum(g['coverage_score'] for g in domain_gaps) / len(domain_gaps)
            radar[domain] = round(avg_cov * 100, 1)

    # ── Overlay saved progress ────────────
    try:
        user_roadmap = UserRoadmap.objects.get(user=request.user, role=role)
        saved = {sp.role_skill_id: sp.status for sp in SkillProgress.objects.filter(user_roadmap=user_roadmap)}
        for g in gap_data:
            if g['role_skill_id'] in saved:
                g['status'] = saved[g['role_skill_id']]
    except UserRoadmap.DoesNotExist:
        pass

    return Response({
        'role':        ITRoleSerializer(role).data,
        'user_skills': user_skills,
        'summary': {
            'total':            total,
            'covered':          covered,
            'partial':          partial,
            'missing':          missing,
            'coverage_percent': round((covered / total * 100) if total else 0, 1),
        },
        'timeline': {
            'total_hours_remaining': round(total_hours, 1),
            'phase_hours':           {str(k): round(v, 1) for k, v in phase_hours.items()},
        },
        'radar_data':       radar,
        'skill_gaps':       gap_data,
        'roadmap_phases':   role.roadmap_phases,
        'roadmap_overview': role.roadmap_overview,
    }, status=status.HTTP_200_OK)


# ─────────────────────────────────────────
# UPDATE PROGRESS — Auto-add learned skill
# ─────────────────────────────────────────

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def update_progress(request):
    role_id       = request.data.get('role_id')
    role_skill_id = request.data.get('role_skill_id')
    new_status    = request.data.get('status', 'not_started')

    if not role_id or not role_skill_id:
        return Response({'error': 'role_id and role_skill_id are required.'}, status=400)

    valid_statuses = ['not_started', 'learning', 'learned']
    if new_status not in valid_statuses:
        return Response({'error': f'Status must be one of: {", ".join(valid_statuses)}'}, status=400)

    try:
        role       = ITRole.objects.get(pk=role_id)
        role_skill = RoleSkill.objects.get(pk=role_skill_id, role=role)
    except (ITRole.DoesNotExist, RoleSkill.DoesNotExist):
        return Response({'error': 'Role or skill not found.'}, status=404)

    roadmap, _ = UserRoadmap.objects.get_or_create(
        user=request.user, role=role, defaults={'is_active': True},
    )
    progress, _ = SkillProgress.objects.get_or_create(
        user_roadmap=roadmap, role_skill=role_skill,
    )
    progress.status = new_status
    progress.save(update_fields=['status', 'updated_at'])

    skill_added_to_resume = False

    # ── Auto-add to resume when marked learned ──
    if new_status == 'learned':
        try:
            from resume_parser.models import ResumeProfile, ExtractedSkill

            resume_profile, created = ResumeProfile.objects.get_or_create(
                user=request.user,
                defaults={'processing_status': 'none'},
            )

            _, was_created = ExtractedSkill.objects.get_or_create(
                resume_profile=resume_profile,
                canonical_name=role_skill.canonical_name,
                defaults={
                    'skill_name':     role_skill.skill_name,
                    'confidence':     0.85,
                    'source_section': 'skills',
                },
            )

            if was_created:
                # Update processing status so matching engine picks it up
                if resume_profile.processing_status in ('none', 'failed'):
                    resume_profile.processing_status = 'completed'
                    resume_profile.save(update_fields=['processing_status'])

                # Notify user
                try:
                    from dashboard.utils import create_notification
                    create_notification(
                        user=request.user,
                        notification_type='system',
                        title='Skill Added to Your Profile',
                        message=f'"{role_skill.skill_name}" has been added to your resume skills.',
                        action_url='/dashboard/seeker',
                    )
                except Exception:
                    pass

                skill_added_to_resume = True

        except Exception as e:
            print(f"Auto-add skill to resume error: {e}")

    return Response({
        'message':                f'Skill marked as {new_status}.',
        'skill_name':             role_skill.skill_name,
        'status':                 new_status,
        'skill_added_to_resume':  skill_added_to_resume,
    }, status=status.HTTP_200_OK)


# ─────────────────────────────────────────
# MY PROGRESS
# ─────────────────────────────────────────

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_progress(request):
    roadmaps = UserRoadmap.objects.filter(user=request.user, is_active=True).select_related('role')
    result = []
    for rm in roadmaps:
        total    = rm.role.required_skills.count()
        learned  = SkillProgress.objects.filter(user_roadmap=rm, status='learned').count()
        learning = SkillProgress.objects.filter(user_roadmap=rm, status='learning').count()
        result.append({
            'role_id':        rm.role.pk,
            'role_name':      rm.role.name,
            'role_icon':      rm.role.icon,
            'total_skills':   total,
            'learned':        learned,
            'learning':       learning,
            'completion_pct': round((learned / total * 100) if total else 0, 1),
        })
    return Response({'roadmaps': result}, status=status.HTTP_200_OK)