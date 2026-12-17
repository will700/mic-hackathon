# Lamella learning curve, PARTIAL (20 of 25 fold x seed units complete)

Units used (fold, seed): [(0, 0), (0, 1), (0, 2), (0, 3), (0, 4), (1, 0), (1, 1), (1, 2), (1, 3), (1, 4), (2, 0), (2, 1), (3, 0), (3, 1), (3, 2), (3, 3), (3, 4), (4, 0), (4, 1), (4, 2)]. Rows read: 487. Same maths as `closed_loop_lamella_curve.py`; no receipt. Held-out wrong pixels, mean over sequences; difference to random in pp with a 95% sequence-bootstrap CI (negative = fewer wrong pixels than random).

| K | Strategy | Held-out seq error | Δ vs random (pp, 95% CI) | fold×seed runs beating random |
|---:|---|---:|---|---:|
| 10 | `base` | 5.47% | — | — |
| 10 | `random` | 3.60% | — | — |
| 10 | `arrival` | 4.29% | +0.69 (+0.14 to +1.41) | 6/20 |
| 10 | `mc_worst_1m` | 3.21% | -0.40 (-0.69 to -0.12) | 12/20 |
| 10 | `mc_diverse_1m` | 3.06% | -0.54 (-0.82 to -0.28) | 17/20 |
| 10 | `oracle` | 3.69% | +0.09 (-0.25 to +0.44) | 10/20 |
| 15 | `base` | 5.47% | — | — |
| 15 | `random` | 3.58% | — | — |
| 15 | `arrival` | 3.89% | +0.30 (-0.11 to +0.86) | 10/20 |
| 15 | `mc_worst_1m` | 3.23% | -0.36 (-0.66 to -0.05) | 13/20 |
| 15 | `mc_diverse_1m` | 3.04% | -0.54 (-0.90 to -0.24) | 17/20 |
| 15 | `oracle` | 3.35% | -0.24 (-0.63 to +0.13) | 14/20 |
| 20 | `base` | 5.47% | — | — |
| 20 | `random` | 3.48% | — | — |
| 20 | `arrival` | 3.55% | +0.07 (-0.23 to +0.39) | 8/20 |
| 20 | `mc_worst_1m` | 3.05% | -0.43 (-0.82 to -0.09) | 15/20 |
| 20 | `mc_diverse_1m` | 3.02% | -0.46 (-0.88 to -0.12) | 16/20 |
| 20 | `oracle` | 3.04% | -0.44 (-0.92 to -0.05) | 15/20 |
