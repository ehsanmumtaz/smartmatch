"""API tests (use a temporary test database)."""
import pytest
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from rest_framework.test import APIClient

pytestmark = pytest.mark.django_db
User = get_user_model()
REG = {'first_name': 'Test', 'last_name': 'User', 'email': 'pytest@example.com',
       'password': 'Strong#Pass2026', 'password2': 'Strong#Pass2026', 'role': 'job_seeker'}


def client():
    return APIClient(SERVER_NAME='localhost')


def make(role, email):
    u = User(email=email, username=email.split('@')[0], first_name='A', last_name='B', role=role, is_email_verified=True)
    u.set_password('Strong#Pass2026'); u.save(); return u


def test_register_returns_201_without_tokens():
    r = client().post('/api/auth/register/', REG, format='json')
    assert r.status_code == 201
    assert 'tokens' not in r.json() and 'access' not in r.json()


def test_register_duplicate_email_400():
    client().post('/api/auth/register/', REG, format='json')
    r = client().post('/api/auth/register/', REG, format='json')
    assert r.status_code == 400


def test_login_wrong_password_401():
    make('job_seeker', 'login@example.com')
    r = client().post('/api/auth/login/', {'email': 'login@example.com', 'password': 'wrong'}, format='json')
    assert r.status_code == 401


def test_me_requires_token():
    assert client().get('/api/auth/me/').status_code == 401


def test_public_job_list():
    assert client().get('/api/jobs/').status_code == 200


def test_seeker_cannot_post_job():
    c = client(); c.force_authenticate(make('job_seeker', 's@example.com'))
    r = c.post('/api/jobs/', {'title': 'X', 'description': 'x' * 120, 'required_skills': ['Python']}, format='json')
    assert r.status_code == 403


def test_resume_upload_rejects_non_pdf():
    c = client(); c.force_authenticate(make('job_seeker', 'cv@example.com'))
    f = SimpleUploadedFile('cv.docx', b'not a pdf', content_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document')
    r = c.post('/api/resume/upload/', {'resume': f}, format='multipart')
    assert r.status_code == 400
