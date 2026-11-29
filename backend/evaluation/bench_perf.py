"""Step 4: performance measurements for PERF-01, 02, 03, 05, 06 (review items Q4, T8).

Run on the machine whose specs you will report, with MySQL, Redis and the Celery
worker running and nothing heavy open. Run setup_eval_data.py and
upload_eval_resumes.py first.
    python evaluation/bench_perf.py
"""
import os, time, statistics, json
from evalcommon import api_client, User, get_or_create_user, load_json, KIT, out_dir, hardware, now, EMPLOYER_EMAIL
from django.core.files.uploadedfile import SimpleUploadedFile
from jobs.models import JobListing
from resume_parser.models import ResumeProfile

def stats(xs):
    xs = sorted(xs)
    if not xs: return None
    p95 = xs[min(len(xs) - 1, int(round(0.95 * (len(xs) - 1))))]
    return {'n': len(xs), 'median_s': round(statistics.median(xs), 3), 'p95_s': round(p95, 3),
            'min_s': round(xs[0], 3), 'max_s': round(xs[-1], 3)}

R = {'run_at': now(), 'hardware': hardware(), 'active_jobs': JobListing.objects.filter(status='active').count()}
seeker = User.objects.get(email='eval.seeker01@evaluation.com')
employer = User.objects.get(email=EMPLOYER_EMAIL)

# PERF-01 ranked match list
try:
    from matching.models import MatchResult
    c = api_client(seeker); cold, warm = [], []
    for i in range(20):
        MatchResult.objects.filter(user=seeker).delete()
        t = time.time(); r = c.get('/api/matching/results/'); cold.append(time.time() - t)
        assert r.status_code == 200, r.status_code
        t = time.time(); c.get('/api/matching/results/'); warm.append(time.time() - t)
    R['PERF-01 match list (no cached results)'] = stats(cold)
    R['PERF-01 match list (repeat request)'] = stats(warm)
except Exception as e:
    R['PERF-01'] = f'ERROR: {e!r}'
print(f'[{now()}] PERF-01 done')

# PERF-02 job embedding after posting
try:
    c = api_client(employer); xs = []; made = []
    base = load_json('data/jobs.json')[0]
    for i in range(10):
        payload = {k: base[k] for k in ('title', 'company', 'location', 'job_type', 'experience_level', 'salary_range', 'description')}
        payload['title'] = f'Benchmark job {i}'; payload['required_skills'] = base['required_skills']
        t = time.time(); r = c.post('/api/jobs/', payload, format='json')
        assert r.status_code in (200, 201), (r.status_code, r.content[:200])
        jid = r.json().get('id') or r.json().get('job', {}).get('id')
        while time.time() - t < 60:
            j = JobListing.objects.get(pk=jid)
            if j.embedding_status == 'completed': break
            time.sleep(0.2)
        xs.append(time.time() - t); made.append(jid)
    R['PERF-02 job embedding after posting'] = stats(xs)
    JobListing.objects.filter(pk__in=made).delete()
except Exception as e:
    R['PERF-02'] = f'ERROR: {e!r}'
print(f'[{now()}] PERF-02 done')

# PERF-03 resume processing (10 resumes, temporary accounts)
try:
    xs = []; temp = []
    for i, r in enumerate(load_json('data/resumes.json')[:10]):
        u = get_or_create_user(f'bench.seeker{i:02d}@evaluation.com', 'job_seeker', 'Bench', f'Seeker{i}'); temp.append(u.pk)
        with open(os.path.join(KIT, 'data', 'resumes_pdf', f'{r["code"]}.pdf'), 'rb') as fh:
            up = SimpleUploadedFile('cv.pdf', fh.read(), content_type='application/pdf')
        t = time.time(); resp = api_client(u).post('/api/resume/upload/', {'resume': up}, format='multipart')
        assert resp.status_code < 300, resp.status_code
        while time.time() - t < 180:
            p = ResumeProfile.objects.filter(user=u).first()
            if p and p.processing_status in ('completed', 'failed'): break
            time.sleep(0.2)
        xs.append(time.time() - t)
    R['PERF-03 resume processing (upload to completed)'] = stats(xs)
    User.objects.filter(pk__in=temp).delete()
except Exception as e:
    R['PERF-03'] = f'ERROR: {e!r}'
print(f'[{now()}] PERF-03 done')

# PERF-05 CV generation
try:
    u = get_or_create_user('bench.cv@evaluation.com', 'job_seeker', 'Bench', 'CV'); c = api_client(u); xs = []
    pd = {"full_name": "Bench CV", "email": "bench.cv@evaluation.com", "phone": "+92-300-0000000", "location": "Lahore, Pakistan",
          "linkedin_url": "", "github_url": "", "summary": "Computer Science graduate interested in backend development.",
          "education": [{"degree": "BS Computer Science", "institution": "COMSATS University", "city": "Wah Cantt", "year_start": "2021", "year_end": "2025", "cgpa": "3.4"}],
          "experience": [], "skills": ["Python", "Django", "MySQL", "Git", "React"],
          "projects": [{"name": "SmartMatch", "tech_stack": "Python, Django", "description": "Job matching portal", "github_url": ""}],
          "certifications": []}
    for i in range(10):
        t = time.time(); r = c.post('/api/cv/generate/', {'template': ['classic', 'modern', 'minimal'][i % 3], 'profile_data': pd}, format='json')
        xs.append(time.time() - t); assert r.status_code in (200, 201), r.status_code
    R['PERF-05 CV generation request'] = stats(xs)
    u.delete()
except Exception as e:
    R['PERF-05'] = f'ERROR: {e!r}'
print(f'[{now()}] PERF-05 done')

# PERF-06 roadmap gap analysis
try:
    from career_roadmap.models import ITRole
    role = ITRole.objects.order_by('id').first(); c = api_client(seeker); xs = []
    for i in range(20):
        t = time.time(); r = c.get(f'/api/roadmap/roles/{role.id}/gap/'); xs.append(time.time() - t)
        assert r.status_code == 200, r.status_code
    R['PERF-06 roadmap gap analysis'] = stats(xs)
    R['PERF-06 role'] = f'{role.name} ({role.required_skills.count()} role skills)'
except Exception as e:
    R['PERF-06'] = f'ERROR: {e!r}'
print(f'[{now()}] PERF-06 done')

OUT = out_dir('perf')
json.dump(R, open(os.path.join(OUT, 'perf_results.json'), 'w'), indent=1)
print(json.dumps(R, indent=1)); print(f'\nSaved to {OUT}. Send me this folder.')
