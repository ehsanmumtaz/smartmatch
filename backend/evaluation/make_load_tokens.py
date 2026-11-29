"""PERF-04 preparation: issue access tokens for 50 test accounts, so the load test
does not hammer /api/auth/login/ (which is rate-limited to 10 per minute by design).
    python evaluation/make_load_tokens.py
"""
import os, json
from evalcommon import get_or_create_user, User, HERE, now
from rest_framework_simplejwt.tokens import RefreshToken

users = list(User.objects.filter(email__startswith='eval.seeker').order_by('email'))
for i in range(len(users) + 1, 51):
    users.append(get_or_create_user(f'load.user{i:02d}@evaluation.com', 'job_seeker', 'Load', f'User{i}'))
tokens = [str(RefreshToken.for_user(u).access_token) for u in users[:50]]
with open(os.path.join(HERE, 'load_tokens.json'), 'w') as fh:
    json.dump(tokens, fh)
print(f'[{now()}] {len(tokens)} access tokens written to evaluation/load_tokens.json (valid 60 minutes)')
