"""
Celery configuration for SmartMatch.

What runs here:
  - Resume NLP pipeline (async — user doesn't wait)
  - SBERT embedding computation for new jobs (async)
  - Scheduled cleanup of stuck processing states
  - Scheduled batch embedding computation every 30 mins
"""
import os
from celery import Celery

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

app = Celery('smartmatch')

# Reads all CELERY_* settings from Django settings.py
app.config_from_object('django.conf:settings', namespace='CELERY')

# Auto-finds tasks.py in every installed app
app.autodiscover_tasks()


@app.task(bind=True, ignore_result=True)
def debug_task(self):
    print(f'Request: {self.request!r}')