# SmartMatch extended evaluation (2026-11-28 18:59:48)

Seekers 30 (dev 10, test 20), jobs 100, judged pairs 900, labelled by both 900.
Agreement: raw 0.800, Cohen kappa 0.665, weighted kappa 0.749; unresolved disagreements 0.

| Method | P@3 | P@5 | NDCG@5 | NDCG@10 | MRR |
|---|---|---|---|---|---|
| TF-IDF | 0.483 [0.333, 0.633] | 0.380 [0.270, 0.490] | 0.773 [0.701, 0.844] | 0.893 [0.842, 0.938] | 0.653 [0.470, 0.825] |
| Plain SBERT | 0.400 [0.233, 0.567] | 0.390 [0.250, 0.540] | 0.750 [0.664, 0.831] | 0.851 [0.783, 0.908] | 0.578 [0.387, 0.767] |
| Fixed equal weights (rest as SmartMatch) | 0.700 [0.533, 0.867] | 0.640 [0.480, 0.790] | 0.940 [0.885, 0.984] | 0.949 [0.910, 0.981] | 0.733 [0.550, 0.892] |
| No skill coverage (rest as SmartMatch) | 0.700 [0.517, 0.867] | 0.630 [0.470, 0.780] | 0.920 [0.856, 0.974] | 0.874 [0.827, 0.917] | 0.721 [0.542, 0.887] |
| No seniority factor (rest as SmartMatch) | 0.400 [0.267, 0.533] | 0.370 [0.250, 0.490] | 0.732 [0.653, 0.809] | 0.869 [0.824, 0.912] | 0.530 [0.362, 0.698] |
| SmartMatch (full) | 0.700 [0.533, 0.850] | 0.640 [0.480, 0.780] | 0.940 [0.885, 0.984] | 0.949 [0.909, 0.979] | 0.733 [0.558, 0.892] |
| SmartMatch, tuned temperature T=0.02 | 0.650 [0.483, 0.817] | 0.630 [0.480, 0.770] | 0.932 [0.882, 0.974] | 0.945 [0.906, 0.977] | 0.752 [0.568, 0.910] |

Paired comparison (full SmartMatch minus method, test seekers):
- TF-IDF: P@5 diff +0.260 [+0.180, +0.340], p=0.0002; NDCG@10 diff +0.055 [+0.028, +0.083], p=0.0032; MRR diff +0.081 [+0.019, +0.157], p=0.0770
- Plain SBERT: P@5 diff +0.250 [+0.170, +0.340], p=0.0003; NDCG@10 diff +0.098 [+0.055, +0.142], p=0.0005; MRR diff +0.155 [+0.022, +0.295], p=0.0554
- Fixed equal weights (rest as SmartMatch): P@5 diff +0.000 [+0.000, +0.000], p=1.0000; NDCG@10 diff +0.000 [+0.000, +0.000], p=1.0000; MRR diff +0.000 [+0.000, +0.000], p=1.0000
- No skill coverage (rest as SmartMatch): P@5 diff +0.010 [-0.020, +0.050], p=0.6869; NDCG@10 diff +0.074 [+0.043, +0.106], p=0.0007; MRR diff +0.013 [+0.000, +0.037], p=0.6767
- No seniority factor (rest as SmartMatch): P@5 diff +0.270 [+0.190, +0.350], p=0.0002; NDCG@10 diff +0.080 [+0.047, +0.113], p=0.0006; MRR diff +0.203 [+0.096, +0.324], p=0.0061
- SmartMatch, tuned temperature T=0.02: P@5 diff +0.010 [+0.000, +0.030], p=0.6767; NDCG@10 diff +0.004 [-0.003, +0.009], p=0.1278; MRR diff -0.018 [-0.075, +0.020], p=0.9837

Temperature chosen on dev: T=0.02 (dev NDCG@10 by T: {1.0: 0.9684292038422866, 0.5: 0.9684292038422866, 0.2: 0.9685529801079718, 0.1: 0.9685529801079718, 0.05: 0.9654376880943707, 0.02: 0.9747254043876014}); mean weight spread T=1: 0.040, tuned: 0.840.
Score bands: {'green_n': 32, 'green_labelled_2': 0.71875, 'red_n': 409, 'red_labelled_0': 0.823960880195599}
Additivity (TC-24): max |score - (0.4 sem + 0.6 cov) x seniority| = 0.0080 -> PASS
Skill extraction: {'micro_precision': 0.9090909090909091, 'micro_recall': 1.0, 'micro_f1': 0.9523809523809523, 'macro_f1': 0.9547666666666665}
Average run_full_match time: 0.052 s per pair on {'platform': 'Windows-10-10.0.26200-SP0', 'processor': 'AMD64 Family 25 Model 80 Stepping 0, AuthenticAMD', 'logical_cpus': 12, 'python': '3.11.9', 'ram_gb': 15.4}