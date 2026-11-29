"""End-to-end API flows (temporary test database; Celery runs eagerly)."""
import os
import pytest
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from rest_framework.test import APIClient

from jobs.models import JobListing, Application
from matching.models import MatchResult
from resume_parser.models import ResumeProfile, ExtractedSkill

pytestmark = pytest.mark.django_db
User = get_user_model()
KIT = os.path.join(settings.BASE_DIR, 'evaluation', 'kit_data')
DESC = ('We are hiring a developer to build REST APIs with Python and Django, write tests, '
        'review code and work with the frontend team on new features for our customers.')


def user(role, email, **extra):
    u = User(email=email, username=email.split('@')[0], first_name='T', last_name='U',
             role=role, is_email_verified=True, **extra)
    u.set_password('Strong#Pass2026'); u.save(); return u


def client(u=None):
    c = APIClient(SERVER_NAME='localhost')
    if u: c.force_authenticate(u)
    return c


@pytest.fixture
def world():
    emp = user('employer', 'emp@example.com')
    seeker = user('job_seeker', 'seek@example.com')
    admin = user('admin', 'admin@example.com', is_staff=True)
    prof = ResumeProfile.objects.create(user=seeker, processing_status='completed', experience_level='junior',
                                        skills_text='Python, Django, MySQL, Git',
                                        experience_text='Intern backend developer building REST APIs with Django.',
                                        education_text='BS Computer Science')
    for s in ['Python', 'Django', 'MySQL', 'Git']:
        ExtractedSkill.objects.create(resume_profile=prof, skill_name=s.lower(), canonical_name=s, source_section='skills')
    jobs = [JobListing.objects.create(employer=emp, title=f'Python Developer {lvl}', company='Test Co', location='Lahore',
                                      job_type='full_time', experience_level=lvl, description=DESC,
                                      required_skills=['Python', 'Django', 'MySQL'], status='active', source='employer')
            for lvl in ('entry', 'mid', 'senior')]
    return dict(emp=emp, seeker=seeker, admin=admin, prof=prof, jobs=jobs)


def test_match_results_scores_all_jobs_once(world):
    c = client(world['seeker'])
    r = c.get('/api/matching/results/')
    assert r.status_code == 200
    m = r.json()['matches']
    assert len(m) == 3 and r.json()['new_computed'] == 3
    assert [x['match_score'] for x in m] == sorted((x['match_score'] for x in m), reverse=True)
    assert m[0]['experience_level'] == 'entry'          # junior seeker: entry job ranks first
    assert all(x['explanation'] for x in m)
    r2 = c.get('/api/matching/results/')
    assert r2.json()['new_computed'] == 0               # second request uses the cache


def test_single_job_match_has_seniority(world):
    senior = world['jobs'][2]
    r = client(world['seeker']).get(f'/api/matching/job/{senior.pk}/')
    assert r.status_code == 200
    assert r.json()['weights_used']['seniority_factor'] == 0.6
    assert 'reduced' in r.json()['explanation']


def test_cold_start_preliminary_scores(world):
    r = client(world['seeker']).post('/api/matching/cold-start/', {'skills': ['Python', 'Django']}, format='json')
    assert r.status_code == 200 and r.json()['is_cold_start'] is True
    assert r.json()['matches']


def test_employer_posts_and_edits_job(world):
    c = client(world['emp'])
    r = c.post('/api/jobs/', {'title': 'Backend Engineer', 'description': DESC, 'job_type': 'full_time',
                              'experience_level': 'mid', 'required_skills': ['Python']}, format='json')
    assert r.status_code == 201
    job = world['jobs'][0]
    MatchResult.objects.create(user=world['seeker'], job=job, match_score=50, semantic_score=50, skill_coverage=50)
    r = c.patch(f'/api/jobs/{job.pk}/', {'title': 'Python Developer (edited)'}, format='json')
    assert r.status_code == 200
    job.refresh_from_db()
    assert job.embedding_status == 'pending'
    assert not MatchResult.objects.filter(job=job).exists()   # stale scores removed
    assert c.get('/api/jobs/my-jobs/').status_code == 200
    assert c.get('/api/jobs/stats/').status_code == 200
    assert c.patch(f'/api/jobs/{job.pk}/toggle-status/').status_code == 200


def test_validation_errors(world):
    c = client(world['emp'])
    r = c.post('/api/jobs/', {'title': 'Dev', 'description': 'short', 'job_type': 'full_time',
                              'experience_level': 'mid', 'required_skills': ['Python']}, format='json')
    assert r.status_code == 400


def test_apply_shortlist_withdraw(world):
    job = world['jobs'][0]; s = client(world['seeker']); e = client(world['emp'])
    r = s.post(f'/api/jobs/{job.pk}/apply/')
    assert r.status_code == 201
    assert s.post(f'/api/jobs/{job.pk}/apply/').status_code == 400       # duplicate refused
    app = Application.objects.get(job=job, applicant=world['seeker'])
    assert app.match_score is not None
    assert s.get('/api/jobs/applications/my/').status_code == 200
    assert e.get(f'/api/jobs/{job.pk}/candidates/').status_code == 200
    assert e.patch(f'/api/jobs/applications/{app.pk}/status/', {'status': 'shortlisted'}, format='json').status_code == 200
    assert e.patch(f'/api/jobs/applications/{app.pk}/status/', {'status': 'nonsense'}, format='json').status_code == 400
    # once shortlisted it can no longer be withdrawn; a fresh application can
    assert s.delete(f'/api/jobs/applications/{app.pk}/withdraw/').status_code == 400
    job2 = world['jobs'][1]
    assert s.post(f'/api/jobs/{job2.pk}/apply/').status_code == 201
    app2 = Application.objects.get(job=job2, applicant=world['seeker'])
    assert s.delete(f'/api/jobs/applications/{app2.pk}/withdraw/').status_code == 200
    app2.refresh_from_db(); assert app2.status == 'withdrawn'
    assert s.post(f'/api/jobs/{world["jobs"][2].pk}/save/').status_code in (200, 201)


def test_admin_approves_and_rejects(world):
    a = client(world['admin'])
    mk = lambda n: JobListing.objects.create(title=f'Scraped job {n}', company='X', location='Lahore', description=DESC,
                                             required_skills=['Python'], status='pending', source='rozee',
                                             external_id=f'T-{n}')
    j1, j2 = mk(1), mk(2)
    assert a.get('/api/jobs/pending/').status_code == 200
    assert a.post(f'/api/jobs/{j1.pk}/approve/').status_code == 200
    assert a.post(f'/api/jobs/{j2.pk}/reject/').status_code == 200
    j1.refresh_from_db(); j2.refresh_from_db()
    assert (j1.status, j2.status) == ('active', 'rejected')
    assert client(world['seeker']).post(f'/api/jobs/{j2.pk}/approve/').status_code == 403
    assert a.get('/api/jobs/admin/stats/').status_code == 200


def test_resume_upload_end_to_end():
    seeker = user('job_seeker', 'upload@example.com'); c = client(seeker)
    with open(os.path.join(KIT, 'data', 'resumes_pdf', 'EVAL-R04.pdf'), 'rb') as fh:
        f = SimpleUploadedFile('cv.pdf', fh.read(), content_type='application/pdf')
    r = c.post('/api/resume/upload/', {'resume': f}, format='multipart')
    assert r.status_code in (200, 201, 202)
    p = ResumeProfile.objects.get(user=seeker)
    assert p.processing_status == 'completed' and p.skills.count() > 3
    assert c.get('/api/resume/status/').status_code == 200
    assert c.get('/api/resume/skills/').status_code == 200
    assert c.get('/api/resume/profile/').status_code == 200
    assert c.delete('/api/resume/delete/').status_code in (200, 204)


def test_admin_deactivates_user_tc41(world):
    a = client(world['admin']); s = world['seeker']
    r = a.patch(f'/api/auth/admin/users/{s.pk}/', {'is_active': False}, format='json')
    assert r.status_code == 200 and r.json()['user']['is_active'] is False
    r = client().post('/api/auth/login/', {'email': s.email, 'password': 'Strong#Pass2026'}, format='json')
    assert r.status_code == 403 and 'deactivated' in r.json()['error']
    assert client(world['seeker']).patch(f'/api/auth/admin/users/{world["emp"].pk}/', {'is_active': False}, format='json').status_code == 403
    assert a.patch(f'/api/auth/admin/users/{world["admin"].pk}/', {'is_active': False}, format='json').status_code == 400
    assert a.patch(f'/api/auth/admin/users/{s.pk}/', {'is_active': True}, format='json').status_code == 200
