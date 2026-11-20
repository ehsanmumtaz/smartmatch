"""
FILE: backend/career_roadmap/admin_views.py   (NEW FILE)

Admin-only CRUD for the career role taxonomy (SRS: "role taxonomy editor").
"""
from django.utils.text import slugify
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import ITRole, RoleSkill, UserRoadmap

CATEGORIES   = [c[0] for c in ITRole.CATEGORY_CHOICES]
SKILL_LEVELS = [c[0] for c in RoleSkill.SKILL_LEVEL_CHOICES]


def _is_admin(user):
    return user.role == 'admin' or user.is_staff


def _forbidden():
    return Response({'error': 'Admin only.'}, status=status.HTTP_403_FORBIDDEN)


def _role_dict(role, with_skills=False):
    data = {
        'id':            role.pk,
        'name':          role.name,
        'slug':          role.slug,
        'description':   role.description,
        'category':      role.category,
        'icon':          role.icon,
        'is_active':     role.is_active,
        'display_order': role.display_order,
        'skills_count':  role.required_skills.count(),
    }
    if with_skills:
        data['skills'] = [
            _skill_dict(s)
            for s in role.required_skills.order_by('learning_phase', '-importance_score')
        ]
    return data


def _skill_dict(s):
    return {
        'id':               s.pk,
        'role':             s.role_id,
        'skill_name':       s.skill_name,
        'canonical_name':   s.canonical_name,
        'skill_level':      s.skill_level,
        'importance_score': s.importance_score,
        'learning_phase':   s.learning_phase,
        'phase_name':       s.phase_name,
        'estimated_hours':  s.estimated_hours,
    }


def _unique_slug(name, exclude_pk=None):
    base = slugify(name) or 'role'
    slug, n = base, 2
    qs = ITRole.objects.all()
    if exclude_pk:
        qs = qs.exclude(pk=exclude_pk)
    while qs.filter(slug=slug).exists():
        slug = f'{base}-{n}'
        n += 1
    return slug


def _apply_skill_fields(skill, data):
    """Validate and apply skill fields. Returns an error string or None."""
    if 'skill_name' in data:
        name = str(data['skill_name']).strip()
        if not name:
            return 'Skill name is required.'
        skill.skill_name = name
        # canonical name follows the display name unless explicitly given
        skill.canonical_name = str(data.get('canonical_name') or name).strip()

    if 'skill_level' in data:
        if data['skill_level'] not in SKILL_LEVELS:
            return f'skill_level must be one of: {", ".join(SKILL_LEVELS)}'
        skill.skill_level = data['skill_level']

    if 'importance_score' in data:
        try:
            imp = float(data['importance_score'])
        except (TypeError, ValueError):
            return 'importance_score must be a number between 0 and 1.'
        if imp < 0 or imp > 1:
            return 'importance_score must be between 0 and 1.'
        skill.importance_score = imp
        skill.tfidf_score      = round(imp * 0.6, 3)
        skill.semantic_score   = round(imp * 0.4, 3)

    if 'learning_phase' in data:
        try:
            phase = int(data['learning_phase'])
        except (TypeError, ValueError):
            return 'learning_phase must be a whole number.'
        if phase < 1 or phase > 6:
            return 'learning_phase must be between 1 and 6.'
        skill.learning_phase = phase

    if 'phase_name' in data:
        skill.phase_name = str(data['phase_name']).strip()[:100]

    if 'estimated_hours' in data:
        try:
            hrs = float(data['estimated_hours'])
        except (TypeError, ValueError):
            return 'estimated_hours must be a number.'
        if hrs <= 0 or hrs > 1000:
            return 'estimated_hours must be between 1 and 1000.'
        skill.estimated_hours = hrs

    return None


# ─────────────────────────────────────────
# ROLES
# ─────────────────────────────────────────

@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def admin_roles(request):
    """
    GET  /api/roadmap/admin/roles/  -> all roles (including inactive)
    POST /api/roadmap/admin/roles/  -> create a role
    """
    if not _is_admin(request.user):
        return _forbidden()

    if request.method == 'GET':
        roles = ITRole.objects.all().order_by('display_order', 'name')
        return Response({'roles': [_role_dict(r) for r in roles]})

    name = str(request.data.get('name', '')).strip()
    if not name:
        return Response({'error': 'Role name is required.'}, status=400)
    if ITRole.objects.filter(name__iexact=name).exists():
        return Response({'error': 'A role with this name already exists.'}, status=400)

    category = request.data.get('category', 'development')
    if category not in CATEGORIES:
        return Response({'error': f'category must be one of: {", ".join(CATEGORIES)}'}, status=400)

    last = ITRole.objects.order_by('-display_order').first()
    role = ITRole.objects.create(
        name=name,
        slug=_unique_slug(name),
        description=str(request.data.get('description', '')).strip(),
        category=category,
        icon=str(request.data.get('icon', '')).strip()[:50],
        is_active=bool(request.data.get('is_active', True)),
        display_order=(last.display_order + 1) if last else 1,
    )
    return Response(_role_dict(role, with_skills=True), status=status.HTTP_201_CREATED)


@api_view(['GET', 'PATCH', 'DELETE'])
@permission_classes([IsAuthenticated])
def admin_role_detail(request, pk):
    """
    GET    /api/roadmap/admin/roles/<id>/  -> role with all its skills
    PATCH  /api/roadmap/admin/roles/<id>/  -> edit role fields
    DELETE /api/roadmap/admin/roles/<id>/  -> delete (only if nobody uses it)
    """
    if not _is_admin(request.user):
        return _forbidden()

    try:
        role = ITRole.objects.get(pk=pk)
    except ITRole.DoesNotExist:
        return Response({'error': 'Role not found.'}, status=404)

    if request.method == 'GET':
        return Response(_role_dict(role, with_skills=True))

    if request.method == 'PATCH':
        data = request.data

        if 'name' in data:
            name = str(data['name']).strip()
            if not name:
                return Response({'error': 'Role name cannot be empty.'}, status=400)
            if ITRole.objects.filter(name__iexact=name).exclude(pk=role.pk).exists():
                return Response({'error': 'A role with this name already exists.'}, status=400)
            if name != role.name:
                role.name = name
                role.slug = _unique_slug(name, exclude_pk=role.pk)

        if 'category' in data:
            if data['category'] not in CATEGORIES:
                return Response({'error': f'category must be one of: {", ".join(CATEGORIES)}'}, status=400)
            role.category = data['category']

        if 'description' in data:
            role.description = str(data['description']).strip()
        if 'icon' in data:
            role.icon = str(data['icon']).strip()[:50]
        if 'is_active' in data:
            role.is_active = bool(data['is_active'])

        role.save()
        return Response(_role_dict(role, with_skills=True))

    # DELETE
    in_use = UserRoadmap.objects.filter(role=role).count()
    if in_use > 0:
        return Response(
            {'error': f'{in_use} user(s) have progress on this role. Deactivate it instead of deleting.'},
            status=400,
        )
    role.delete()
    return Response({'message': 'Role deleted.'})


# ─────────────────────────────────────────
# SKILLS
# ─────────────────────────────────────────

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def admin_add_skill(request, pk):
    """POST /api/roadmap/admin/roles/<role_id>/skills/ -> add a required skill."""
    if not _is_admin(request.user):
        return _forbidden()

    try:
        role = ITRole.objects.get(pk=pk)
    except ITRole.DoesNotExist:
        return Response({'error': 'Role not found.'}, status=404)

    data = dict(request.data)
    # request.data values may be lists on form posts; JSON posts are plain
    data = {k: (v[0] if isinstance(v, list) else v) for k, v in data.items()}

    if not str(data.get('skill_name', '')).strip():
        return Response({'error': 'Skill name is required.'}, status=400)

    skill = RoleSkill(
        role=role,
        skill_level='important',
        importance_score=0.7,
        learning_phase=2,
        phase_name='Core Skills',
        estimated_hours=15.0,
        display_order=role.required_skills.count(),
    )
    err = _apply_skill_fields(skill, data)
    if err:
        return Response({'error': err}, status=400)

    if RoleSkill.objects.filter(role=role, canonical_name__iexact=skill.canonical_name).exists():
        return Response({'error': 'This role already has that skill.'}, status=400)

    skill.save()
    return Response(_skill_dict(skill), status=status.HTTP_201_CREATED)


@api_view(['PATCH', 'DELETE'])
@permission_classes([IsAuthenticated])
def admin_skill_detail(request, pk):
    """
    PATCH  /api/roadmap/admin/skills/<id>/  -> edit a required skill
    DELETE /api/roadmap/admin/skills/<id>/  -> remove it from the role
    """
    if not _is_admin(request.user):
        return _forbidden()

    try:
        skill = RoleSkill.objects.get(pk=pk)
    except RoleSkill.DoesNotExist:
        return Response({'error': 'Skill not found.'}, status=404)

    if request.method == 'DELETE':
        skill.delete()
        return Response({'message': 'Skill removed.'})

    err = _apply_skill_fields(skill, request.data)
    if err:
        return Response({'error': err}, status=400)

    clash = RoleSkill.objects.filter(
        role=skill.role, canonical_name__iexact=skill.canonical_name,
    ).exclude(pk=skill.pk).exists()
    if clash:
        return Response({'error': 'This role already has that skill.'}, status=400)

    skill.save()
    return Response(_skill_dict(skill))


@api_view(['GET', 'PATCH'])
@permission_classes([IsAuthenticated])
def admin_thresholds(request):
    """
    GET  /api/roadmap/admin/thresholds/  -> current threshold values
    PATCH /api/roadmap/admin/thresholds/ -> update .env values at runtime
    NOTE: runtime changes last until server restart.
           Edit .env for permanent changes.
    """
    if not _is_admin(request.user):
        return _forbidden()
 
    from django.conf import settings
 
    current = {
        'covered_threshold': getattr(settings, 'ROADMAP_COVERED_THRESHOLD', 0.80),
        'partial_threshold': getattr(settings, 'ROADMAP_PARTIAL_THRESHOLD', 0.50),
        'note': (
            'Covered >= covered_threshold.  '
            'Partial = partial_threshold..covered_threshold.  '
            'Absent < partial_threshold.  '
            'Permanent changes: edit ROADMAP_COVERED_THRESHOLD and '
            'ROADMAP_PARTIAL_THRESHOLD in backend/.env then restart Django.'
        ),
    }
 
    if request.method == 'GET':
        return Response(current)
 
    data = request.data
    if 'covered_threshold' in data:
        val = float(data['covered_threshold'])
        if not 0.5 <= val <= 1.0:
            return Response({'error': 'covered_threshold must be 0.5-1.0'}, status=400)
        settings.ROADMAP_COVERED_THRESHOLD = val
 
    if 'partial_threshold' in data:
        val = float(data['partial_threshold'])
        if not 0.1 <= val <= 0.8:
            return Response({'error': 'partial_threshold must be 0.1-0.8'}, status=400)
        settings.ROADMAP_PARTIAL_THRESHOLD = val
 
    if 'covered_threshold' in data and 'partial_threshold' in data:
        if settings.ROADMAP_COVERED_THRESHOLD <= settings.ROADMAP_PARTIAL_THRESHOLD:
            return Response({'error': 'covered_threshold must be greater than partial_threshold'}, status=400)
 
    return Response({
        'message': 'Thresholds updated for this session. Edit .env for permanent changes.',
        'covered_threshold': getattr(settings, 'ROADMAP_COVERED_THRESHOLD', 0.80),
        'partial_threshold': getattr(settings, 'ROADMAP_PARTIAL_THRESHOLD', 0.50),
    })