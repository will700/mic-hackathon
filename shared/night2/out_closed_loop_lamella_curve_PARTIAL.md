# Lamella learning curve, PARTIAL (13 of 25 fold x seed units complete)

Units used (fold, seed): [(0, 0), (0, 1), (0, 2), (0, 3), (0, 4), (1, 0), (1, 1), (1, 2), (1, 3), (3, 0), (3, 1), (3, 2), (3, 3)]. Rows read: 335. Same maths as `closed_loop_lamella_curve.py`; no receipt. Held-out wrong pixels, mean over sequences; difference to random in pp with a 95% sequence-bootstrap CI (negative = fewer wrong pixels than random).

| K | Strategy | Held-out seq error | Δ vs random (pp, 95% CI) | fold×seed runs beating random |
|---:|---|---:|---|---:|
| 10 | `base` | 5.61% | — | — |
| 10 | `random` | 4.11% | — | — |
| 10 | `arrival` | 4.47% | +0.37 (+0.07 to +0.73) | 4/13 |
| 10 | `mc_worst_1m` | 3.80% | -0.31 (-0.59 to -0.01) | 8/13 |
| 10 | `mc_diverse_1m` | 3.55% | -0.56 (-0.86 to -0.23) | 11/13 |
| 10 | `oracle` | 3.74% | -0.37 (-0.74 to +0.00) | 10/13 |
| 15 | `base` | 5.61% | — | — |
| 15 | `random` | 3.93% | — | — |
| 15 | `arrival` | 3.92% | -0.01 (-0.27 to +0.24) | 8/13 |
| 15 | `mc_worst_1m` | 3.69% | -0.25 (-0.63 to +0.13) | 8/13 |
| 15 | `mc_diverse_1m` | 3.44% | -0.49 (-0.80 to -0.20) | 11/13 |
| 15 | `oracle` | 3.44% | -0.50 (-0.92 to -0.09) | 10/13 |
| 20 | `base` | 5.61% | — | — |
| 20 | `random` | 3.76% | — | — |
| 20 | `arrival` | 3.77% | +0.01 (-0.48 to +0.40) | 4/13 |
| 20 | `mc_worst_1m` | 3.60% | -0.16 (-0.58 to +0.24) | 8/13 |
| 20 | `mc_diverse_1m` | 3.53% | -0.23 (-0.71 to +0.14) | 9/13 |
| 20 | `oracle` | 3.27% | -0.49 (-0.97 to -0.09) | 9/13 |
