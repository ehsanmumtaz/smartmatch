# SmartMatch extended evaluation (2026-11-25 15:52:21)

Seekers 30 (dev 10, test 20), jobs 100, judged pairs 900, labelled by both 900.
Agreement: raw 0.800, Cohen kappa 0.665, weighted kappa 0.749; unresolved disagreements 180.

| Method | P@3 | P@5 | NDCG@5 | NDCG@10 | MRR |
|---|---|---|---|---|---|
| TF-IDF | 0.483 [0.333, 0.633] | 0.380 [0.270, 0.490] | 0.782 [0.697, 0.861] | 0.889 [0.825, 0.943] | 0.647 [0.460, 0.825] |
| Plain SBERT | 0.400 [0.233, 0.567] | 0.380 [0.240, 0.520] | 0.765 [0.676, 0.848] | 0.857 [0.786, 0.916] | 0.574 [0.382, 0.766] |
| Fixed equal weights + coverage | 0.367 [0.233, 0.500] | 0.360 [0.240, 0.480] | 0.745 [0.658, 0.829] | 0.871 [0.823, 0.916] | 0.545 [0.365, 0.724] |
| Context weights, no coverage | 0.433 [0.250, 0.617] | 0.370 [0.240, 0.500] | 0.767 [0.663, 0.865] | 0.871 [0.795, 0.938] | 0.572 [0.378, 0.762] |
| SmartMatch (full) | 0.367 [0.233, 0.500] | 0.360 [0.240, 0.480] | 0.745 [0.658, 0.827] | 0.871 [0.823, 0.916] | 0.545 [0.365, 0.720] |
| SmartMatch, tuned temperature T=0.2 | 0.350 [0.217, 0.483] | 0.340 [0.220, 0.450] | 0.726 [0.642, 0.809] | 0.861 [0.809, 0.907] | 0.511 [0.340, 0.688] |

Paired comparison (full SmartMatch minus method, test seekers):
- TF-IDF: P@5 diff -0.020 [-0.090, +0.050], p=0.7605; NDCG@10 diff -0.018 [-0.054, +0.017], p=0.3803; MRR diff -0.103 [-0.227, +0.014], p=0.1010
- Plain SBERT: P@5 diff -0.020 [-0.070, +0.030], p=0.4664; NDCG@10 diff +0.015 [-0.029, +0.060], p=0.6950; MRR diff -0.030 [-0.176, +0.118], p=0.6493
- Fixed equal weights + coverage: P@5 diff +0.000 [+0.000, +0.000], p=1.0000; NDCG@10 diff -0.000 [-0.000, +0.000], p=0.9837; MRR diff +0.000 [+0.000, +0.000], p=1.0000
- Context weights, no coverage: P@5 diff -0.010 [-0.070, +0.060], p=0.6174; NDCG@10 diff -0.000 [-0.036, +0.042], p=0.5255; MRR diff -0.027 [-0.145, +0.096], p=0.7318
- SmartMatch, tuned temperature T=0.2: P@5 diff +0.020 [+0.000, +0.050], p=0.4246; NDCG@10 diff +0.010 [-0.002, +0.027], p=0.3130; MRR diff +0.033 [-0.017, +0.108], p=0.6869

Temperature chosen on dev: T=0.2 (dev NDCG@10 by T: {1.0: 0.8507950492708558, 0.5: 0.8510715669112967, 0.2: 0.8526480854567728, 0.1: 0.8445109710537111, 0.05: 0.8257068394256656, 0.02: 0.8512613534104159}); mean weight spread T=1: 0.040, tuned: 0.193.
Score bands: {'green_n': 66, 'green_labelled_2': 0.4696969696969697, 'red_n': 354, 'red_labelled_0': 0.9491525423728814}
Additivity (TC-24): max |score - (0.4 sem + 0.6 cov)| = 0.0080 -> PASS
Skill extraction: {'micro_precision': 0.8488888888888889, 'micro_recall': 0.8681818181818182, 'micro_f1': 0.8584269662921349, 'macro_f1': 0.8523}
Average run_full_match time: 0.157 s per pair on {'platform': 'Windows-10-10.0.26200-SP0', 'processor': 'AMD64 Family 25 Model 80 Stepping 0, AuthenticAMD', 'logical_cpus': 12, 'python': '3.11.9', 'ram_gb': 15.4}