# SmartMatch extended evaluation (2026-11-25 16:26:38)

Seekers 30 (dev 10, test 20), jobs 100, judged pairs 900, labelled by both 900.
Agreement: raw 0.800, Cohen kappa 0.665, weighted kappa 0.749; unresolved disagreements 0.

| Method | P@3 | P@5 | NDCG@5 | NDCG@10 | MRR |
|---|---|---|---|---|---|
| TF-IDF | 0.483 [0.333, 0.633] | 0.380 [0.270, 0.490] | 0.773 [0.701, 0.844] | 0.893 [0.842, 0.938] | 0.653 [0.470, 0.825] |
| Plain SBERT | 0.400 [0.233, 0.567] | 0.390 [0.250, 0.540] | 0.750 [0.664, 0.831] | 0.851 [0.783, 0.908] | 0.578 [0.387, 0.767] |
| Fixed equal weights + coverage | 0.367 [0.233, 0.500] | 0.360 [0.240, 0.480] | 0.730 [0.651, 0.807] | 0.871 [0.825, 0.913] | 0.550 [0.373, 0.725] |
| Context weights, no coverage | 0.433 [0.250, 0.617] | 0.380 [0.250, 0.510] | 0.760 [0.668, 0.846] | 0.873 [0.807, 0.931] | 0.580 [0.390, 0.767] |
| SmartMatch (full) | 0.367 [0.233, 0.500] | 0.360 [0.240, 0.480] | 0.730 [0.652, 0.806] | 0.871 [0.827, 0.913] | 0.550 [0.372, 0.724] |
| SmartMatch, tuned temperature T=0.2 | 0.350 [0.217, 0.483] | 0.340 [0.220, 0.450] | 0.711 [0.633, 0.788] | 0.861 [0.812, 0.906] | 0.516 [0.349, 0.690] |

Paired comparison (full SmartMatch minus method, test seekers):
- TF-IDF: P@5 diff -0.020 [-0.090, +0.050], p=0.7605; NDCG@10 diff -0.022 [-0.057, +0.009], p=0.3313; MRR diff -0.103 [-0.227, +0.014], p=0.1010
- Plain SBERT: P@5 diff -0.030 [-0.090, +0.030], p=0.2858; NDCG@10 diff +0.021 [-0.023, +0.064], p=0.4440; MRR diff -0.029 [-0.175, +0.118], p=0.7916
- Fixed equal weights + coverage: P@5 diff +0.000 [+0.000, +0.000], p=1.0000; NDCG@10 diff +0.000 [-0.000, +0.000], p=0.7319; MRR diff +0.000 [+0.000, +0.000], p=1.0000
- Context weights, no coverage: P@5 diff -0.020 [-0.070, +0.030], p=0.5013; NDCG@10 diff -0.001 [-0.036, +0.035], p=0.6811; MRR diff -0.030 [-0.147, +0.091], p=0.7318
- SmartMatch, tuned temperature T=0.2: P@5 diff +0.020 [+0.000, +0.050], p=0.4246; NDCG@10 diff +0.010 [-0.002, +0.027], p=0.2204; MRR diff +0.033 [-0.017, +0.108], p=0.6869

Temperature chosen on dev: T=0.2 (dev NDCG@10 by T: {1.0: 0.8441313981763775, 0.5: 0.8444079158168185, 0.2: 0.8459844343622945, 0.1: 0.8384323457090369, 0.05: 0.8195989999519011, 0.02: 0.8449770500394991}); mean weight spread T=1: 0.040, tuned: 0.193.
Score bands: {'green_n': 66, 'green_labelled_2': 0.4696969696969697, 'red_n': 354, 'red_labelled_0': 0.943502824858757}
Additivity (TC-24): max |score - (0.4 sem + 0.6 cov)| = 0.0080 -> PASS
Skill extraction: {'micro_precision': 0.8488888888888889, 'micro_recall': 0.8681818181818182, 'micro_f1': 0.8584269662921349, 'macro_f1': 0.8523}
Average run_full_match time: 0.128 s per pair on {'platform': 'Windows-10-10.0.26200-SP0', 'processor': 'AMD64 Family 25 Model 80 Stepping 0, AuthenticAMD', 'logical_cpus': 12, 'python': '3.11.9', 'ram_gb': 15.4}