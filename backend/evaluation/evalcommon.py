"""Shared helpers for the SmartMatch evaluation scripts.

Copy the whole `scripts` folder into  backend/evaluation/  and run every script
from the backend folder, e.g.   python evaluation/setup_eval_data.py
"""
import os, sys, json, platform, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
BACKEND = os.path.dirname(HERE)
KIT = os.path.join(HERE, 'kit_data')          # copy of the kit's data/ and annotation/ folders
sys.path.insert(0, BACKEND)
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

import django  # noqa: E402
django.setup()

from django.contrib.auth import get_user_model  # noqa: E402

EVAL_PASSWORD = 'EvalPass#2026'
EMPLOYER_EMAIL = 'eval.employer@evaluation.com'
ADMIN_EMAIL = 'eval.admin@evaluation.com'
User = get_user_model()


def now():
    return datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')


def load_json(name):
    with open(os.path.join(KIT, name), encoding='utf-8') as fh:
        return json.load(fh)


def get_or_create_user(email, role, first='Eval', last='User', **extra):
    u = User.objects.filter(email=email).first()
    if u is None:
        u = User(email=email, username=email.split('@')[0][:150], first_name=first, last_name=last, role=role)
    for k, v in extra.items():
        setattr(u, k, v)
    if hasattr(u, 'is_email_verified'):
        u.is_email_verified = True
    u.is_active = True
    u.set_password(EVAL_PASSWORD)
    u.save()
    return u


def api_client(user=None):
    from rest_framework.test import APIClient
    c = APIClient(SERVER_NAME='localhost')
    if user is not None:
        c.force_authenticate(user=user)
    return c


def hardware():
    info = {'platform': platform.platform(), 'processor': platform.processor() or platform.machine(),
            'logical_cpus': os.cpu_count(), 'python': platform.python_version()}
    try:
        import psutil
        info['ram_gb'] = round(psutil.virtual_memory().total / 1024 ** 3, 1)
    except Exception:
        try:
            import ctypes
            class MS(ctypes.Structure):
                _fields_ = [('dwLength', ctypes.c_ulong), ('dwMemoryLoad', ctypes.c_ulong),
                            ('ullTotalPhys', ctypes.c_ulonglong), ('ullAvailPhys', ctypes.c_ulonglong),
                            ('ullTotalPageFile', ctypes.c_ulonglong), ('ullAvailPageFile', ctypes.c_ulonglong),
                            ('ullTotalVirtual', ctypes.c_ulonglong), ('ullAvailVirtual', ctypes.c_ulonglong),
                            ('sullAvailExtendedVirtual', ctypes.c_ulonglong)]
            m = MS(); m.dwLength = ctypes.sizeof(MS)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
            info['ram_gb'] = round(m.ullTotalPhys / 1024 ** 3, 1)
        except Exception:
            info['ram_gb'] = 'unknown'
    return info


def out_dir(prefix):
    d = os.path.join(HERE, f'{prefix}_{datetime.datetime.now().strftime("%Y%m%d_%H%M")}')
    os.makedirs(d, exist_ok=True)
    return d
