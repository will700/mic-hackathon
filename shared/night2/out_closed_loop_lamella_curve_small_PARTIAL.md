# Lamella learning curve, PARTIAL (25 of 25 fold x seed units complete)

Units used (fold, seed): [(0, 0), (0, 1), (0, 2), (0, 3), (0, 4), (1, 0), (1, 1), (1, 2), (1, 3), (1, 4), (2, 0), (2, 1), (2, 2), (2, 3), (2, 4), (3, 0), (3, 1), (3, 2), (3, 3), (3, 4), (4, 0), (4, 1), (4, 2), (4, 3), (4, 4)]. Rows read: 400. Same maths as `closed_loop_lamella_curve.py`; no receipt. Held-out wrong pixels, mean over sequences; difference to random in pp with a 95% sequence-bootstrap CI (negative = fewer wrong pixels than random).

| K | Strategy | Held-out seq error | Δ vs random (pp, 95% CI) | fold×seed runs beating random |
|---:|---|---:|---|---:|
| 3 | `base` | 5.82% | — | — |
| 3 | `random` | 4.55% | — | — |
| 3 | `arrival` | 5.23% | +0.68 (+0.34 to +1.05) | 6/25 |
| 3 | `mc_worst_1m` | 4.61% | +0.06 (-0.26 to +0.41) | 13/25 |
| 3 | `mc_diverse_1m` | 4.34% | -0.22 (-0.56 to +0.13) | 14/25 |
| 3 | `oracle` | 4.21% | -0.34 (-0.85 to +0.15) | 17/25 |
| 5 | `base` | 5.82% | — | — |
| 5 | `random` | 4.46% | — | — |
| 5 | `arrival` | 4.49% | +0.03 (-0.21 to +0.30) | 13/25 |
| 5 | `mc_worst_1m` | 3.91% | -0.55 (-1.07 to -0.09) | 18/25 |
| 5 | `mc_diverse_1m` | 3.80% | -0.66 (-1.15 to -0.24) | 20/25 |
| 5 | `oracle` | 3.94% | -0.52 (-1.20 to +0.03) | 18/25 |
