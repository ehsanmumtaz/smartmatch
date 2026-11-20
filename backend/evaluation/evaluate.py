"""
SmartMatch — Accuracy Evaluation Script
========================================
Compares three retrieval methods against manually annotated ground truth.

Methods:
  1. TF-IDF Keyword Baseline    — classic bag-of-words cosine similarity
  2. Fixed-Weight SBERT          — SBERT embeddings, equal weights, no context
  3. SmartMatch (Ours)           — full system: dynamic weights + SHAP

Metrics:
  Precision@K, NDCG@K (graded relevance), MRR

Usage:
    cd backend
    python evaluation/evaluate.py
"""

import os
import sys
import math
import csv
from pathlib import Path

# ── Django setup ───────────────────────────────────────────────────────────────
BASE_DIR = Path(__file__).resolve().parent.parent   # backend/
sys.path.insert(0, str(BASE_DIR))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

import django
django.setup()

from users.models import CustomUser
from jobs.models import JobListing
from matching.sbert_engine import run_full_match

# ── Config ─────────────────────────────────────────────────────────────────────
GT_FILE = Path(__file__).parent / 'ground_truth.csv'


# ── Helper: safely convert any field to string ────────────────────────────────
def _s(val):
    """Convert field value to string safely (handles None, list, str)."""
    if val is None:
        return ''
    if isinstance(val, list):
        return ' '.join(str(v) for v in val)
    return str(val)


def _job_text(job):
    """Build a single text string from all relevant job fields."""
    return " ".join(filter(None, [
        _s(job.title),
        _s(job.description),
        _s(getattr(job, 'required_skills',      None)),
        _s(getattr(job, 'skills_required',      None)),
        _s(getattr(job, 'required_skills_text', None)),
        _s(getattr(job, 'skills',               None)),
    ]))


# ══════════════════════════════════════════════════════════════════════════════
#  GROUND TRUTH LOADER
# ══════════════════════════════════════════════════════════════════════════════
def load_ground_truth():
    """Returns {seeker_email: {job_id: relevance_score (0/1/2)}}"""
    gt = {}
    with open(GT_FILE, newline='', encoding='utf-8') as f:
        for row in csv.DictReader(f):
            email     = row['seeker_email'].strip()
            job_id    = int(row['job_id'])
            relevance = int(row['relevance'])
            gt.setdefault(email, {})[job_id] = relevance
    return gt


# ══════════════════════════════════════════════════════════════════════════════
#  IR METRICS
# ══════════════════════════════════════════════════════════════════════════════
def precision_at_k(ranked_rel, k):
    return sum(1 for r in ranked_rel[:k] if r >= 1) / k

def dcg_at_k(ranked_rel, k):
    return sum(
        (2**r - 1) / math.log2(i + 2)
        for i, r in enumerate(ranked_rel[:k])
    )

def ndcg_at_k(ranked_rel, ideal_rel, k):
    idcg = dcg_at_k(sorted(ideal_rel, reverse=True), k)
    return dcg_at_k(ranked_rel, k) / idcg if idcg > 0 else 0.0

def mean_reciprocal_rank(ranked_rel):
    for i, r in enumerate(ranked_rel, start=1):
        if r >= 1:
            return 1.0 / i
    return 0.0

def avg(lst):
    return sum(lst) / len(lst) if lst else 0.0


# ══════════════════════════════════════════════════════════════════════════════
#  METHOD 1 — TF-IDF KEYWORD BASELINE
# ══════════════════════════════════════════════════════════════════════════════
def tfidf_score(resume_text, job_text):
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    if not resume_text.strip() or not job_text.strip():
        return 0.0
    try:
        vec = TfidfVectorizer(stop_words='english', ngram_range=(1, 2))
        mat = vec.fit_transform([resume_text, job_text])
        return float(cosine_similarity(mat[0:1], mat[1:2])[0][0]) * 100
    except Exception:
        return 0.0


# ══════════════════════════════════════════════════════════════════════════════
#  METHOD 2 — FIXED-WEIGHT SBERT BASELINE
# ══════════════════════════════════════════════════════════════════════════════
_sbert_model = None

def _get_sbert():
    global _sbert_model
    if _sbert_model is None:
        from sentence_transformers import SentenceTransformer
        print("  [loading SBERT model — first time only]")
        _sbert_model = SentenceTransformer('all-MiniLM-L6-v2')
    return _sbert_model

def fixed_sbert_score(resume_profile, job):
    """Plain SBERT cosine similarity — no dynamic weights, no skill breakdown."""
    from sklearn.metrics.pairwise import cosine_similarity

    resume_text = " ".join(filter(None, [
        _s(resume_profile.skills_text),
        _s(resume_profile.experience_text),
        _s(resume_profile.summary_text),
        _s(resume_profile.education_text),
    ]))
    job_text = _job_text(job)

    if not resume_text.strip() or not job_text.strip():
        return 0.0
    try:
        model = _get_sbert()
        embs  = model.encode([resume_text, job_text])
        sim   = cosine_similarity([embs[0]], [embs[1]])[0][0]
        return float(max(0.0, sim)) * 100
    except Exception as e:
        print(f"    ⚠️  Fixed SBERT error: {e}")
        return 0.0


# ══════════════════════════════════════════════════════════════════════════════
#  METHOD 3 — SMARTMATCH (full system)
# ══════════════════════════════════════════════════════════════════════════════
def smartmatch_score(resume_profile, job):
    try:
        result = run_full_match(resume_profile, job)
        return float(result.get('match_score') or 0)
    except Exception as e:
        print(f"    ⚠️  SmartMatch error: {e}")
        return 0.0


# ══════════════════════════════════════════════════════════════════════════════
#  MAIN EVALUATION LOOP
# ══════════════════════════════════════════════════════════════════════════════
def evaluate():
    gt = load_ground_truth()

    METHODS = ['TF-IDF Baseline', 'Fixed-Weight SBERT', 'SmartMatch (Ours)']
    accum   = {m: {'p3':[], 'p5':[], 'ndcg3':[], 'ndcg5':[], 'mrr':[]} for m in METHODS}

    n_seekers = len(gt)
    n_pairs   = sum(len(v) for v in gt.values())

    print(f"\n{'='*66}")
    print(f"  SmartMatch FYP — Accuracy Evaluation")
    print(f"  {n_seekers} seekers  |  {n_pairs} annotated pairs  |  3 methods")
    print(f"{'='*66}")

    for idx, (email, job_gt) in enumerate(gt.items(), 1):
        print(f"\n[{idx}/{n_seekers}] {email}")

        try:
            user           = CustomUser.objects.get(email=email)
            resume_profile = user.resume_profile
        except CustomUser.DoesNotExist:
            print(f"  ⚠️  User not found — skipping")
            continue
        except Exception as e:
            print(f"  ⚠️  {e} — skipping")
            continue

        job_ids  = list(job_gt.keys())
        jobs_map = {j.id: j for j in JobListing.objects.filter(id__in=job_ids)}

        resume_tfidf = " ".join(filter(None, [
            _s(resume_profile.raw_text),
            _s(resume_profile.skills_text),
            _s(resume_profile.experience_text),
        ]))

        scored = {m: [] for m in METHODS}

        for job_id, relevance in job_gt.items():
            job = jobs_map.get(job_id)
            if not job:
                print(f"  ⚠️  Job {job_id} not found — skipping")
                continue

            s1 = tfidf_score(resume_tfidf, _job_text(job))
            s2 = fixed_sbert_score(resume_profile, job)
            s3 = smartmatch_score(resume_profile, job)

            print(f"  Job {job_id:>3} | GT={relevance} | TF-IDF={s1:5.1f}  SBERT={s2:5.1f}  Smart={s3:5.1f}")

            scored['TF-IDF Baseline'].append((s1, relevance))
            scored['Fixed-Weight SBERT'].append((s2, relevance))
            scored['SmartMatch (Ours)'].append((s3, relevance))

        ideal_rel = list(job_gt.values())

        for method in METHODS:
            pairs      = sorted(scored[method], key=lambda x: x[0], reverse=True)
            ranked_rel = [r for _, r in pairs]

            accum[method]['p3'].append(precision_at_k(ranked_rel, 3))
            accum[method]['p5'].append(precision_at_k(ranked_rel, 5))
            accum[method]['ndcg3'].append(ndcg_at_k(ranked_rel, ideal_rel, 3))
            accum[method]['ndcg5'].append(ndcg_at_k(ranked_rel, ideal_rel, 5))
            accum[method]['mrr'].append(mean_reciprocal_rank(ranked_rel))

    # ── Results Table ──────────────────────────────────────────────────────────
    print(f"\n\n{'='*66}")
    print(f"  RESULTS TABLE")
    print(f"{'='*66}")
    print(f"{'Method':<24} {'P@3':>6} {'P@5':>6} {'NDCG@3':>8} {'NDCG@5':>8} {'MRR':>7}")
    print(f"{'-'*66}")

    for method in METHODS:
        a       = accum[method]
        p3      = avg(a['p3'])
        p5      = avg(a['p5'])
        ndcg3   = avg(a['ndcg3'])
        ndcg5   = avg(a['ndcg5'])
        mrr_val = avg(a['mrr'])
        arrow   = "  ◄ Our System" if method == 'SmartMatch (Ours)' else ""
        print(f"{method:<24} {p3:>6.3f} {p5:>6.3f} {ndcg3:>8.3f} {ndcg5:>8.3f} {mrr_val:>7.3f}{arrow}")

    print(f"{'='*66}")

    sm_ndcg5 = avg(accum['SmartMatch (Ours)']['ndcg5'])
    fw_ndcg5 = avg(accum['Fixed-Weight SBERT']['ndcg5'])
    tf_ndcg5 = avg(accum['TF-IDF Baseline']['ndcg5'])
    sm_mrr   = avg(accum['SmartMatch (Ours)']['mrr'])
    fw_mrr   = avg(accum['Fixed-Weight SBERT']['mrr'])
    tf_mrr   = avg(accum['TF-IDF Baseline']['mrr'])

    def pct(new, base):
        return (new - base) / base * 100 if base > 0 else 0.0

    print(f"\n  SmartMatch vs Fixed-Weight SBERT:")
    print(f"    NDCG@5 : {fw_ndcg5:.3f}  →  {sm_ndcg5:.3f}  (+{pct(sm_ndcg5, fw_ndcg5):.1f}%)")
    print(f"    MRR    : {fw_mrr:.3f}  →  {sm_mrr:.3f}  (+{pct(sm_mrr, fw_mrr):.1f}%)")
    print(f"\n  SmartMatch vs TF-IDF:")
    print(f"    NDCG@5 : {tf_ndcg5:.3f}  →  {sm_ndcg5:.3f}  (+{pct(sm_ndcg5, tf_ndcg5):.1f}%)")
    print(f"    MRR    : {tf_mrr:.3f}  →  {sm_mrr:.3f}  (+{pct(sm_mrr, tf_mrr):.1f}%)")
    print(f"\n  Copy the RESULTS TABLE above into your FYP report (Chapter 4).\n")


if __name__ == '__main__':
    evaluate()