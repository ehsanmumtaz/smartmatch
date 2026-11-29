"""Step 3: extended evaluation (review items T2, T4, T6, Q5).

Needs: the two filled annotation workbooks in evaluation/labels/ (any file names
starting with annotator_A and annotator_B), and optionally labels/adjudicated.csv
(columns pair_id,label) with the agreed label for every disagreement.

    python evaluation/run_evaluation.py

Writes evaluation/results_<date>/ : results.md, results.json, per_seeker.csv,
pair_scores.csv, disagreements.csv, extraction.csv
"""
import os, glob, csv, json, math, time, random, re
import numpy as np
from evalcommon import load_json, User, HERE, out_dir, hardware, now
from jobs.models import JobListing
from resume_parser.models import ResumeProfile
from matching import sbert_engine as E

T0 = time.time()
jobs_meta = {j['code']: j for j in load_json('data/jobs.json')}
res_meta = {r['code']: r for r in load_json('data/resumes.json')}
gt_skills = load_json('data/skills_ground_truth.json')
pairs = list(csv.DictReader(open(os.path.join(HERE, 'kit_data', 'annotation', 'judged_pairs.csv'))))

# ------------------------------------------------------------------ labels
def read_labels(prefix):
    from openpyxl import load_workbook
    files = sorted(glob.glob(os.path.join(HERE, 'labels', prefix + '*.xlsx')))
    if not files:
        raise SystemExit(f'No labels/{prefix}*.xlsx found. Put both filled workbooks in evaluation/labels/.')
    wb = load_workbook(files[0], data_only=True)
    ws = wb['Label here'] if 'Label here' in wb.sheetnames else wb['Pairs']
    pid_col = lab_col = None
    out = {}
    for row in ws.iter_rows(values_only=True):
        if pid_col is None:  # find the header row
            cells = [str(c).strip().lower() if c is not None else '' for c in row]
            if 'pair_id' in cells:
                pid_col = cells.index('pair_id')
                lab_col = next(i for i, c in enumerate(cells) if c.startswith('label'))
            continue
        pid, lab = row[pid_col], row[lab_col]
        if pid and str(pid).startswith('EVAL-R') and lab not in (None, ''):
            out[str(pid)] = int(lab)
    return out, os.path.basename(files[0])

LA, fa = read_labels('annotator_A')
LB, fb = read_labels('annotator_B')
both = [p['pair_id'] for p in pairs if p['pair_id'] in LA and p['pair_id'] in LB]
from sklearn.metrics import cohen_kappa_score
kappa_w = float(cohen_kappa_score([LA[k] for k in both], [LB[k] for k in both], weights='linear'))
kappa_u = float(cohen_kappa_score([LA[k] for k in both], [LB[k] for k in both]))
agree = sum(LA[k] == LB[k] for k in both) / len(both)
adj = {}
adj_path = os.path.join(HERE, 'labels', 'adjudicated.csv')
if os.path.exists(adj_path):
    for row in csv.DictReader(open(adj_path, encoding='utf-8-sig')):
        row = {(k or '').strip().lower(): (v or '').strip() for k, v in row.items()}
        if row.get('pair_id') and row.get('label') in ('0', '1', '2'):
            adj[row['pair_id']] = int(row['label'])
final, unresolved = {}, 0
for k in both:
    if LA[k] == LB[k]: final[k] = LA[k]
    elif k in adj: final[k] = adj[k]
    else: final[k] = (LA[k] + LB[k]) // 2; unresolved += 1

# ------------------------------------------------------------------ objects
jobs = {j.external_id: j for j in JobListing.objects.filter(external_id__startswith='EVAL-J')}
profiles = {}
for code, r in res_meta.items():
    u = User.objects.get(email=r['email'])
    p = ResumeProfile.objects.filter(user=u, processing_status='completed').prefetch_related('skills').first()
    if p is None:
        raise SystemExit(f'{code} ({r["email"]}) has no completed resume. Run upload_eval_resumes.py first.')
    profiles[code] = p
DIM = len(E.encode_text('dimension probe'))
def enc(t):
    t = (t or '').strip()
    return np.zeros(DIM) if not t else np.asarray(E.encode_text(t), dtype=float)
def cos(a, b):
    na, nb = np.linalg.norm(a), np.linalg.norm(b)
    return 0.0 if na == 0 or nb == 0 else float(np.dot(a, b) / (na * nb))
def job_text(j):
    rs = j.required_skills if isinstance(j.required_skills, list) else [str(j.required_skills)]
    return f'{j.title}. {j.description} {" ".join(rs)}'
def resume_text(p):
    return p.raw_text or ' '.join(filter(None, [p.summary_text, p.skills_text, p.experience_text, p.education_text, p.projects_text]))

# cached encodings (computed once)
uskills = {c: [s.canonical_name for s in p.skills.all()] for c, p in profiles.items()}
# same section texts as run_full_match (skills section falls back to the extracted skill list)
sec = {c: {'skills': enc(p.skills_text or ' '.join(uskills[c])), 'experience': enc(p.experience_text or ''),
           'education': enc(p.education_text or '')} for c, p in profiles.items()}
jemb = {c: np.asarray(E.get_or_compute_job_embedding(j), dtype=float) for c, j in jobs.items()}
raw = {}
for c, j in jobs.items():
    w = E.compute_context_weights(j.description)
    r = w.get('raw_similarities')
    if r is None:
        pe = getattr(E, '_PROTOTYPE_EMBEDDINGS')
        v = enc(j.description); r = {s: max(0.0, cos(v, np.asarray(pe[s]))) for s in ('skills', 'experience', 'education')}
    raw[c] = r

from sklearn.feature_extraction.text import TfidfVectorizer
corpus = [resume_text(profiles[c]) for c in profiles] + [job_text(jobs[c]) for c in jobs]
tfv = TfidfVectorizer(stop_words='english', sublinear_tf=True).fit(corpus)
R_TF = {c: tfv.transform([resume_text(p)]) for c, p in profiles.items()}
J_TF = {c: tfv.transform([job_text(j)]) for c, j in jobs.items()}
R_SB = {c: enc(resume_text(p)) for c, p in profiles.items()}
J_SB = {c: enc(job_text(j)) for c, j in jobs.items()}
COV = {}
def coverage(rc, jc):
    if (rc, jc) not in COV:
        js = jobs[jc].required_skills if isinstance(jobs[jc].required_skills, list) else []
        COV[(rc, jc)] = float(E.compute_skill_coverage(uskills[rc], js))
    return COV[(rc, jc)]
def weights_T(jc, T):
    r = raw[jc]; v = np.array([r['skills'], r['experience'], r['education']]) / T
    e = np.exp(v - v.max()); w = e / e.sum()
    return dict(zip(('skills', 'experience', 'education'), w))
def sem(rc, jc, w):
    comp = sum(w[s] * sec[rc][s] for s in ('skills', 'experience', 'education'))
    return 100 * max(0.0, cos(comp, jemb[jc]))

# ------------------------------------------------------------------ scoring
EQ = {'skills': 1 / 3, 'experience': 1 / 3, 'education': 1 / 3}
scores = {m: {} for m in ['TF-IDF', 'Plain SBERT', 'Fixed equal weights (rest as SmartMatch)',
                          'No skill coverage (rest as SmartMatch)', 'No seniority factor (rest as SmartMatch)',
                          'SmartMatch (full)']}
add_diffs, full_out, t_full, FACT = [], {}, 0.0, {}
from sklearn.metrics.pairwise import cosine_similarity
for p in pairs:
    rc, jc, pid = p['resume_code'], p['job_code'], p['pair_id']
    t1 = time.time(); out = E.run_full_match(profiles[rc], jobs[jc]); t_full += time.time() - t1
    full_out[pid] = out
    f = float((out.get('weights_used') or {}).get('seniority_factor', 1.0)); FACT[pid] = f
    scores['TF-IDF'][pid] = float(cosine_similarity(R_TF[rc], J_TF[jc])[0, 0]) * 100
    scores['Plain SBERT'][pid] = 100 * cos(R_SB[rc], J_SB[jc])
    scores['Fixed equal weights (rest as SmartMatch)'][pid] = min(100, 0.4 * sem(rc, jc, EQ) + 60 * coverage(rc, jc)) * f
    scores['No skill coverage (rest as SmartMatch)'][pid] = sem(rc, jc, weights_T(jc, 1.0)) * f
    cv = float(out['skill_coverage']); cv = cv * 100 if cv <= 1.0 else cv
    base = min(100.0, 0.4 * float(out['semantic_score']) + 0.6 * cv)
    scores['No seniority factor (rest as SmartMatch)'][pid] = base
    scores['SmartMatch (full)'][pid] = float(out['match_score'])
    add_diffs.append(abs(float(out['match_score']) - base * f))

# ------------------------------------------------------------------ metrics
def ranked(method_scores, rc):
    ps = [p for p in pairs if p['resume_code'] == rc and p['pair_id'] in final]
    return sorted(ps, key=lambda p: (-method_scores[p['pair_id']], p['job_code']))
def metrics(method_scores, rc):
    rk = ranked(method_scores, rc); labs = [final[p['pair_id']] for p in rk]
    def dcg(ls): return sum((2 ** l - 1) / math.log2(i + 2) for i, l in enumerate(ls))
    ideal = sorted(labs, reverse=True)
    nd = lambda k: (dcg(labs[:k]) / dcg(ideal[:k])) if dcg(ideal[:k]) > 0 else 0.0
    first = next((i + 1 for i, l in enumerate(labs) if l == 2), None)
    return {'P@3': sum(l == 2 for l in labs[:3]) / 3, 'P@5': sum(l == 2 for l in labs[:5]) / 5,
            'NDCG@5': nd(5), 'NDCG@10': nd(10), 'MRR': 1 / first if first else 0.0}

seekers = sorted(res_meta)
split = {p['resume_code']: p['split'] for p in pairs}
dev = [s for s in seekers if split[s] == 'dev']; test = [s for s in seekers if split[s] == 'test']

# temperature tuned on dev only
GRID = [1.0, 0.5, 0.2, 0.1, 0.05, 0.02]
def tuned_scores(T):
    return {p['pair_id']: min(100, 0.4 * sem(p['resume_code'], p['job_code'], weights_T(p['job_code'], T)) + 60 * coverage(p['resume_code'], p['job_code'])) * FACT[p['pair_id']] for p in pairs}
dev_ndcg = {}
for T in GRID:
    sc = tuned_scores(T); dev_ndcg[T] = float(np.mean([metrics(sc, s)['NDCG@10'] for s in dev]))
T_BEST = max(GRID, key=lambda T: (dev_ndcg[T], T))
scores[f'SmartMatch, tuned temperature T={T_BEST}'] = tuned_scores(T_BEST)
w_spread = [max(weights_T(c, T_BEST).values()) - min(weights_T(c, T_BEST).values()) for c in jobs]
w_spread1 = [max(weights_T(c, 1.0).values()) - min(weights_T(c, 1.0).values()) for c in jobs]

KEYS = ['P@3', 'P@5', 'NDCG@5', 'NDCG@10', 'MRR']
per = {m: {s: metrics(sc, s) for s in test} for m, sc in scores.items()}
rng = np.random.default_rng(2026)
def boot(vals, B=10000):
    vals = np.asarray(vals); idx = rng.integers(0, len(vals), (B, len(vals)))
    m = vals[idx].mean(1); return float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))
summary = {}
for m in scores:
    summary[m] = {}
    for k in KEYS:
        v = [per[m][s][k] for s in test]; lo, hi = boot(v)
        summary[m][k] = {'mean': float(np.mean(v)), 'ci95': [lo, hi]}
from scipy.stats import wilcoxon
FULL = 'SmartMatch (full)'
tests_ = {}
for m in scores:
    if m == FULL: continue
    tests_[m] = {}
    for k in ('P@5', 'NDCG@10', 'MRR'):
        d = np.array([per[FULL][s][k] - per[m][s][k] for s in test])
        lo, hi = boot(d)
        p = 1.0 if np.allclose(d, 0) else float(wilcoxon(d, zero_method='zsplit').pvalue)
        tests_[m][k] = {'mean_diff': float(d.mean()), 'ci95': [lo, hi], 'wilcoxon_p': p}

# score bands vs labels (test pairs)
tp = [p['pair_id'] for p in pairs if split[p['resume_code']] == 'test' and p['pair_id'] in final]
green = [k for k in tp if scores[FULL][k] >= 70]; red = [k for k in tp if scores[FULL][k] < 40]
band = {'green_n': len(green), 'green_labelled_2': (sum(final[k] == 2 for k in green) / len(green)) if green else None,
        'red_n': len(red), 'red_labelled_0': (sum(final[k] == 0 for k in red) / len(red)) if red else None}

# skill extraction (Q5)
ALIAS = {'apache airflow': 'airflow', 'microsoft azure': 'azure', 'oracle db': 'oracle', 'apache kafka': 'kafka',
         'reactjs': 'react', 'react.js': 'react', 'nodejs': 'node.js', 'node': 'node.js', 'expressjs': 'express.js',
         'express': 'express.js', 'postgres': 'postgresql', 'sklearn': 'scikit-learn', 'scikitlearn': 'scikit-learn',
         'restapi': 'rest apis', 'restapis': 'rest apis', 'rest': 'rest apis', 'drf': 'django rest framework',
         'k8s': 'kubernetes', 'ci/cd': 'ci/cd', 'cicd': 'ci/cd', 'js': 'javascript', 'ts': 'typescript',
         'tailwind': 'tailwind css', 'nextjs': 'next.js', 'spark': 'apache spark', 'unittesting': 'unit testing',
         'ml': 'machine learning', 'dl': 'deep learning'}
def norm(s):
    s = s.strip().lower(); k = re.sub(r'[\s\-_]', '', s)
    return ALIAS.get(s, ALIAS.get(k, re.sub(r'\s+', ' ', s)))
ext_rows, TP, FP, FN = [], 0, 0, 0
for code in seekers:
    g = {norm(x) for x in gt_skills[code]}; e = {norm(x) for x in uskills[code]}
    tp_, fp_, fn_ = len(g & e), len(e - g), len(g - e); TP += tp_; FP += fp_; FN += fn_
    pr = tp_ / (tp_ + fp_) if tp_ + fp_ else 0; rc_ = tp_ / (tp_ + fn_) if tp_ + fn_ else 0
    ext_rows.append([code, len(g), len(e), tp_, fp_, fn_, round(pr, 3), round(rc_, 3),
                     round(2 * pr * rc_ / (pr + rc_), 3) if pr + rc_ else 0, '; '.join(sorted(g - e)), '; '.join(sorted(e - g))])
mp = TP / (TP + FP) if TP + FP else 0; mr = TP / (TP + FN) if TP + FN else 0
extraction = {'micro_precision': mp, 'micro_recall': mr, 'micro_f1': 2 * mp * mr / (mp + mr) if mp + mr else 0,
              'macro_f1': float(np.mean([r[8] for r in ext_rows]))}

# ------------------------------------------------------------------ write
OUT = out_dir('results')
res = {'run_at': now(), 'hardware': hardware(), 'files': [fa, fb],
       'dataset': {'seekers': len(seekers), 'jobs': len(jobs), 'judged_pairs': len(pairs), 'labelled_by_both': len(both),
                   'dev_seekers': len(dev), 'test_seekers': len(test)},
       'agreement': {'raw': agree, 'cohen_kappa': kappa_u, 'weighted_kappa_linear': kappa_w,
                     'disagreements': sum(LA[k] != LB[k] for k in both), 'unresolved_used_floor_mean': unresolved},
       'label_distribution_final': {str(l): sum(v == l for v in final.values()) for l in (0, 1, 2)},
       'temperature': {'grid_dev_ndcg10': {str(k): v for k, v in dev_ndcg.items()}, 'chosen': T_BEST,
                       'mean_weight_spread_T1': float(np.mean(w_spread1)), 'mean_weight_spread_tuned': float(np.mean(w_spread))},
       'summary_test': summary, 'paired_tests_vs_full': tests_, 'score_bands': band,
       'additivity_check_TC24': {'pairs': len(add_diffs), 'max_abs_diff': float(max(add_diffs)), 'pass': bool(max(add_diffs) <= 0.01)},
       'extraction_Q5': extraction,
       'timing': {'run_full_match_calls': len(pairs), 'avg_seconds_per_call': t_full / len(pairs), 'total_runtime_s': time.time() - T0}}
json.dump(res, open(os.path.join(OUT, 'results.json'), 'w'), indent=1)
with open(os.path.join(OUT, 'per_seeker.csv'), 'w', newline='') as fh:
    w = csv.writer(fh); w.writerow(['method', 'seeker'] + KEYS)
    for m in scores:
        for s in test: w.writerow([m, s] + [round(per[m][s][k], 4) for k in KEYS])
with open(os.path.join(OUT, 'pair_scores.csv'), 'w', newline='') as fh:
    w = csv.writer(fh); ms = list(scores)
    w.writerow(['pair_id', 'split', 'label_A', 'label_B', 'final'] + ms + ['semantic_score', 'skill_coverage', 'weights_used'])
    for p in pairs:
        k = p['pair_id']; o = full_out[k]
        w.writerow([k, p['split'], LA.get(k), LB.get(k), final.get(k)] + [round(scores[m][k], 3) for m in ms]
                   + [o.get('semantic_score'), o.get('skill_coverage'), json.dumps({a: round(b, 4) for a, b in (o.get('weights_used') or {}).items() if isinstance(b, (int, float))})])
with open(os.path.join(OUT, 'disagreements.csv'), 'w', newline='') as fh:
    w = csv.writer(fh); w.writerow(['pair_id', 'label_A', 'label_B', 'label'])
    for k in both:
        if LA[k] != LB[k]: w.writerow([k, LA[k], LB[k], adj.get(k, '')])
with open(os.path.join(OUT, 'extraction.csv'), 'w', newline='') as fh:
    w = csv.writer(fh); w.writerow(['resume', 'truth', 'extracted', 'TP', 'FP', 'FN', 'precision', 'recall', 'F1', 'missed', 'extra'])
    w.writerows(ext_rows)
L = [f'# SmartMatch extended evaluation ({res["run_at"]})', '',
     f'Seekers {len(seekers)} (dev {len(dev)}, test {len(test)}), jobs {len(jobs)}, judged pairs {len(pairs)}, labelled by both {len(both)}.',
     f'Agreement: raw {agree:.3f}, Cohen kappa {kappa_u:.3f}, weighted kappa {kappa_w:.3f}; unresolved disagreements {unresolved}.', '',
     '| Method | ' + ' | '.join(KEYS) + ' |', '|' + '---|' * (len(KEYS) + 1)]
for m in scores:
    L.append(f'| {m} | ' + ' | '.join(f'{summary[m][k]["mean"]:.3f} [{summary[m][k]["ci95"][0]:.3f}, {summary[m][k]["ci95"][1]:.3f}]' for k in KEYS) + ' |')
L += ['', 'Paired comparison (full SmartMatch minus method, test seekers):']
for m, d in tests_.items():
    L.append(f'- {m}: ' + '; '.join(f'{k} diff {v["mean_diff"]:+.3f} [{v["ci95"][0]:+.3f}, {v["ci95"][1]:+.3f}], p={v["wilcoxon_p"]:.4f}' for k, v in d.items()))
L += ['', f'Temperature chosen on dev: T={T_BEST} (dev NDCG@10 by T: {dev_ndcg}); mean weight spread T=1: {np.mean(w_spread1):.3f}, tuned: {np.mean(w_spread):.3f}.',
      f'Score bands: {band}', f'Additivity (TC-24): max |score - (0.4 sem + 0.6 cov) x seniority| = {max(add_diffs):.4f} -> {"PASS" if max(add_diffs) <= 0.01 else "FAIL"}',
      f'Skill extraction: {extraction}', f'Average run_full_match time: {t_full / len(pairs):.3f} s per pair on {res["hardware"]}']
open(os.path.join(OUT, 'results.md'), 'w').write('\n'.join(L))
print('\n'.join(L)); print(f'\nSaved to {OUT}. Send me this whole folder.')