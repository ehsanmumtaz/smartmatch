"""PERF-04 load test: 50 simulated signed-in users for 10 minutes.

    python evaluation/make_load_tokens.py      (first, in the same hour)
    locust -f evaluation/locustfile.py --headless -u 50 -r 5 -t 10m --host http://127.0.0.1:8000 --csv evaluation/perf04

Each simulated user gets its own token, so the login rate limit (10/min) is not hit.
Login itself is not part of the load: its rate limit is a security feature (SEC requirement).
"""
import os, json, itertools, threading
from locust import HttpUser, task, between

_TOKENS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'load_tokens.json')))
_cycle = itertools.cycle(_TOKENS)
_lock = threading.Lock()


class SmartMatchUser(HttpUser):
    wait_time = between(1, 3)

    def on_start(self):
        with _lock:
            token = next(_cycle)
        self.client.headers['Authorization'] = f'Bearer {token}'

    @task(4)
    def job_list(self):
        self.client.get('/api/jobs/')

    @task(3)
    def profile(self):
        self.client.get('/api/auth/me/')

    @task(2)
    def job_detail(self):
        self.client.get('/api/jobs/?page=2', name='/api/jobs/?page=N')

    @task(1)
    def match_list(self):
        self.client.get('/api/matching/results/')
