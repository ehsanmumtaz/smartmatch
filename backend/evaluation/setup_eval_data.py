"""Step 1: create evaluation accounts and the 100 evaluation jobs (safe to run twice).

    python evaluation/setup_eval_data.py
"""
from evalcommon import *  # noqa: F401,F403  (sets up Django)
from evalcommon import load_json, get_or_create_user, EMPLOYER_EMAIL, ADMIN_EMAIL, EVAL_PASSWORD, now
from jobs.models import JobListing

jobs = load_json('data/jobs.json')
resumes = load_json('data/resumes.json')

employer = get_or_create_user(EMPLOYER_EMAIL, 'employer', 'Evaluation', 'Employer')
get_or_create_user(ADMIN_EMAIL, 'admin', 'Evaluation', 'Admin', is_staff=True)
for r in resumes:
    first, last = r['name'].split(' ', 1)
    get_or_create_user(r['email'], 'job_seeker', first, last)
print(f'[{now()}] accounts ready: 1 employer, 1 admin, {len(resumes)} seekers (password {EVAL_PASSWORD})')

created = 0
for j in jobs:
    obj = JobListing.objects.filter(external_id=j['code']).first()
    fields = dict(employer=employer, title=j['title'], company=j['company'], location=j['location'],
                  job_type=j['job_type'], experience_level=j['experience_level'], salary_range=j['salary_range'],
                  description=j['description'], required_skills=j['required_skills'], status='active', source='employer')
    if obj is None:
        obj = JobListing(external_id=j['code'], **fields); created += 1
    else:
        for k, v in fields.items(): setattr(obj, k, v)
        obj.embedding = None
        obj.embedding_status = 'pending'
    obj.save()
print(f'[{now()}] jobs ready: {created} created, {len(jobs) - created} updated')

from matching.sbert_engine import get_or_compute_job_embedding
done = 0
for obj in JobListing.objects.filter(external_id__startswith='EVAL-J'):
    get_or_compute_job_embedding(obj)
    done += 1
print(f'[{now()}] embeddings computed for {done} evaluation jobs. Next: python evaluation/upload_eval_resumes.py')
