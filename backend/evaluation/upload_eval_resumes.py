"""Step 2: upload the 30 evaluation resumes through the real upload endpoint.

Redis and the Celery worker must be running (the same way you run them for the app).
    python evaluation/upload_eval_resumes.py
"""
import os, time
from evalcommon import load_json, api_client, User, KIT, now
from django.core.files.uploadedfile import SimpleUploadedFile
from resume_parser.models import ResumeProfile

resumes = load_json('data/resumes.json')
TIMEOUT = 180
rows = []
for r in resumes:
    user = User.objects.get(email=r['email'])
    c = api_client(user)
    path = os.path.join(KIT, 'data', 'resumes_pdf', f'{r["code"]}.pdf')
    with open(path, 'rb') as fh:
        up = SimpleUploadedFile(f'{r["code"]}.pdf', fh.read(), content_type='application/pdf')
    t0 = time.time()
    resp = c.post('/api/resume/upload/', {'resume': up}, format='multipart')
    status = 'upload-failed'
    if resp.status_code < 300:
        while time.time() - t0 < TIMEOUT:
            p = ResumeProfile.objects.filter(user=user).first()
            if p and p.processing_status in ('completed', 'failed'):
                status = p.processing_status; break
            time.sleep(1)
        else:
            status = 'timeout (is the Celery worker running?)'
    n = ResumeProfile.objects.get(user=user).skills.count() if status == 'completed' else 0
    rows.append((r['code'], resp.status_code, status, n, round(time.time() - t0, 1)))
    print(f'[{now()}] {r["code"]}: HTTP {resp.status_code}, {status}, {n} skills, {rows[-1][4]} s')
ok = sum(1 for x in rows if x[2] == 'completed')
print(f'\n{ok}/{len(rows)} resumes processed. Next: label the pairs (annotation workbooks), then run '
      'python evaluation/run_evaluation.py')
