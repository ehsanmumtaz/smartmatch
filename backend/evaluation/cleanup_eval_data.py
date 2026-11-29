"""Optional, after the evaluation: hide the 100 evaluation jobs from the live portal.
    python evaluation/cleanup_eval_data.py
"""
from evalcommon import now
from jobs.models import JobListing
n = JobListing.objects.filter(external_id__startswith='EVAL-J').update(status='closed')
print(f'[{now()}] {n} evaluation jobs set to closed (kept in the database for the report).')
