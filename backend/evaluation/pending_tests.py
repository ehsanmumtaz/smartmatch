"""Step 5: run the pending test cases that can be checked through the API
(TC-06, TC-14, TC-15, TC-34, TC-39, TC-47, TC-48) and record date, input and actual output.
TC-24 comes from run_evaluation.py; TC-25, TC-38, TC-41 and TC-42 are manual (see PENDING_TESTS.md).
    python evaluation/pending_tests.py
"""
import os, json, time
from evalcommon import api_client, User, get_or_create_user, KIT, out_dir, now, EVAL_PASSWORD, EMPLOYER_EMAIL, ADMIN_EMAIL
from django.core.files.uploadedfile import SimpleUploadedFile
from jobs.models import JobListing, Application
from resume_parser.models import ResumeProfile

results = []
def record(tc, name, inp, expected, fn):
    t = now()
    try:
        actual, ok = fn()
    except Exception as e:
        actual, ok = f'ERROR: {e!r}', False
    results.append({'test': tc, 'name': name, 'date': t, 'input': inp, 'expected': expected, 'actual': actual, 'result': 'Pass' if ok else 'Fail'})
    print(f'[{t}] {tc} {name}: {"PASS" if ok else "FAIL"} - {actual}')

seeker = User.objects.get(email='eval.seeker01@evaluation.com')
employer = User.objects.get(email=EMPLOYER_EMAIL)
admin = User.objects.get(email=ADMIN_EMAIL)

def tc06():
    c = api_client()
    r = c.post('/api/auth/login/', {'email': seeker.email, 'password': EVAL_PASSWORD}, format='json')
    d = r.json(); tok = d.get('tokens', d)
    r1 = c.post('/api/auth/token/refresh/', {'refresh': tok['refresh']}, format='json')
    new_refresh = r1.json().get('refresh', tok['refresh'])
    c.credentials(HTTP_AUTHORIZATION='Bearer ' + r1.json()['access'])
    c.post('/api/auth/logout/', {'refresh': new_refresh}, format='json')
    c.credentials()
    r2 = c.post('/api/auth/token/refresh/', {'refresh': new_refresh}, format='json')
    return f'refresh -> HTTP {r1.status_code} (new access token: {"access" in r1.json()}); after logout -> HTTP {r2.status_code}', r1.status_code == 200 and r2.status_code == 401
record('TC-06', 'Refresh access token', 'POST /api/auth/token/refresh/ with a valid refresh token; repeat after logout',
       '(a) HTTP 200 with new access token; (b) HTTP 401', tc06)

def upload(user, fname, ctype='application/pdf'):
    with open(os.path.join(KIT, 'test_files', fname), 'rb') as fh:
        up = SimpleUploadedFile(fname, fh.read(), content_type=ctype)
    return api_client(user).post('/api/resume/upload/', {'resume': up}, format='multipart')

def tc14():
    u = get_or_create_user('test.big@evaluation.com', 'job_seeker', 'Test', 'Big')
    size = os.path.getsize(os.path.join(KIT, 'test_files', 'oversized_7MB.pdf')) / 1024 / 1024
    r = upload(u, 'oversized_7MB.pdf'); stored = ResumeProfile.objects.filter(user=u, resume_file__gt='').exists()
    u.delete()
    return f'{size:.1f} MB file -> HTTP {r.status_code}: {r.content[:160].decode(errors="ignore")}; file stored: {stored}', r.status_code == 400 and not stored
record('TC-14', 'Upload a file larger than 5 MB (negative)', 'POST /api/resume/upload/ with a 7.6 MB PDF',
       'HTTP 400 stating the 5 MB limit; no file stored', tc14)

def tc15():
    u = get_or_create_user('test.scan@evaluation.com', 'job_seeker', 'Test', 'Scan')
    r = upload(u, 'scanned_resume.pdf'); t = time.time(); st = None
    while time.time() - t < 120:
        p = ResumeProfile.objects.filter(user=u).first()
        if p and p.processing_status in ('completed', 'failed'): st = p; break
        time.sleep(1)
    msg = (st.error_message or '') if st else 'timeout'
    n = st.skills.count() if st else -1
    out = f'HTTP {r.status_code}; status {st.processing_status if st else "timeout"}; message: {msg[:120]}; skills stored: {n}'
    ok = st is not None and st.processing_status == 'failed' and n == 0
    u.delete(); return out, ok
record('TC-15', 'Scanned (image-only) PDF (negative)', 'Upload an image-only PDF resume and poll the status',
       'Status "failed" with a message suggesting the CV Builder; no skills stored', tc15)

def tc34():
    job = JobListing.objects.filter(external_id__startswith='EVAL-J', status='active').order_by('id').last()
    c = api_client(seeker)
    Application.objects.filter(job=job, applicant=seeker).delete()
    r = c.post(f'/api/jobs/{job.id}/apply/'); app = Application.objects.get(job=job, applicant=seeker)
    r2 = c.delete(f'/api/jobs/applications/{app.id}/withdraw/'); app.refresh_from_db()
    st = app.status; app.delete()
    return f'apply -> HTTP {r.status_code}; withdraw -> HTTP {r2.status_code}; status now "{st}"', st == 'withdrawn'
record('TC-34', 'Withdraw an application', 'POST /api/jobs/{id}/apply/ then DELETE /api/jobs/applications/{id}/withdraw/',
       'Status becomes "withdrawn"', tc34)

def tc39():
    mk = lambda n: JobListing.objects.create(title=f'Scraped test job {n}', company='Test Co', location='Lahore',
        description='Test listing created to verify the administrator approval queue. ' * 4, required_skills=['Python', 'SQL'],
        status='pending', source='rozee', external_id=f'TEST-SCRAPE-{n}-{int(time.time())}')
    a, b = mk('A'), mk('B'); c = api_client(admin)
    r1 = c.post(f'/api/jobs/{a.id}/approve/'); r2 = c.post(f'/api/jobs/{b.id}/reject/')
    a.refresh_from_db(); b.refresh_from_db()
    out = f'approve -> HTTP {r1.status_code}, status {a.status}, embedding {a.embedding_status}, approved_by set {a.approved_by_id is not None}; reject -> HTTP {r2.status_code}, status {b.status}'
    ok = a.status == 'active' and b.status == 'rejected'
    a.delete(); b.delete(); return out, ok
record('TC-39', 'Approve and reject scraped jobs', 'Two pending scraped listings; POST approve on one and reject on the other (admin)',
       'Approved listing active with embedding and approver recorded; rejected listing kept as rejected', tc39)

def tc47():
    from messaging.models import Conversation
    job = JobListing.objects.filter(external_id__startswith='EVAL-J').first()
    conv, _ = Conversation.objects.get_or_create(seeker=seeker, employer=employer, job=job)
    other = get_or_create_user('test.outsider@evaluation.com', 'job_seeker', 'Test', 'Outsider')
    codes = []
    for url in (f'/api/messaging/conversations/{conv.id}/', f'/messaging/conversations/{conv.id}/'):
        r = api_client(other).get(url); codes.append((url, r.status_code))
    other.delete()
    return f'third user GET -> {codes}', all(code in (403, 404) for _, code in codes)
record('TC-47', 'Conversation privacy (negative)', 'Third user requests GET /api/messaging/conversations/{id}/',
       'HTTP 403 or 404; no messages returned', tc47)

def tc48():
    from dashboard.models import Notification
    job = JobListing.objects.filter(external_id__startswith='EVAL-J', status='active').order_by('id').first()
    Application.objects.filter(job=job, applicant=seeker).delete()
    api_client(seeker).post(f'/api/jobs/{job.id}/apply/')
    app = Application.objects.get(job=job, applicant=seeker)
    before = Notification.objects.filter(user=seeker).count()
    r = api_client(employer).patch(f'/api/jobs/applications/{app.id}/status/', {'status': 'shortlisted'}, format='json')
    after = Notification.objects.filter(user=seeker).count()
    n = Notification.objects.filter(user=seeker).order_by('-created_at').first()
    app.delete()
    return f'status change -> HTTP {r.status_code}; seeker notifications {before} -> {after}; latest: "{n.title if n else None}" (unread: {n is not None and not n.is_read})', after == before + 1
record('TC-48', 'In-app notifications', 'Employer changes an application to "shortlisted"',
       'Seeker receives a new unread "status changed" notification', tc48)

OUT = out_dir('pending_tests')
json.dump(results, open(os.path.join(OUT, 'pending_tests.json'), 'w'), indent=1)
print(f'\nSaved to {OUT}. Send me this folder (plus screenshots of the manual tests).')
