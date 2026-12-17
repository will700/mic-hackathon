# Lamella learning curve, PARTIAL (16 of 25 fold x seed units complete)

Units used (fold, seed): [(0, 0), (0, 1), (0, 2), (0, 3), (0, 4), (1, 0), (1, 1), (1, 2), (1, 3), (1, 4), (3, 0), (3, 1), (3, 2), (3, 3), (3, 4), (4, 0)]. Rows read: 392. Same maths as `closed_loop_lamella_curve.py`; no receipt. Held-out wrong pixels, mean over sequences; difference to random in pp with a 95% sequence-bootstrap CI (negative = fewer wrong pixels than random).

| K | Strategy | Held-out seq error | Δ vs random (pp, 95% CI) | fold×seed runs beating random |
|---:|---|---:|---|---:|
| 10 | `base` | 4.50% | — | — |
| 10 | `random` | 3.41% | — | — |
| 10 | `arrival` | 3.59% | +0.18 (-0.12 to +0.53) | 5/16 |
| 10 | `mc_worst_1m` | 3.23% | -0.18 (-0.45 to +0.11) | 9/16 |
| 10 | `mc_diverse_1m` | 3.05% | -0.36 (-0.68 to -0.03) | 13/16 |
| 10 | `oracle` | 3.27% | -0.14 (-0.46 to +0.16) | 10/16 |
| 15 | `base` | 4.50% | — | — |
| 15 | `random` | 3.26% | — | — |
| 15 | `arrival` | 3.34% | +0.08 (-0.12 to +0.29) | 9/16 |
| 15 | `mc_worst_1m` | 3.16% | -0.10 (-0.48 to +0.29) | 9/16 |
| 15 | `mc_diverse_1m` | 3.06% | -0.20 (-0.59 to +0.22) | 13/16 |
| 15 | `oracle` | 3.20% | -0.06 (-0.54 to +0.42) | 12/16 |
| 20 | `base` | 4.50% | — | — |
| 20 | `random` | 3.23% | — | — |
| 20 | `arrival` | 3.07% | -0.15 (-0.59 to +0.18) | 6/16 |
| 20 | `mc_worst_1m` | 3.01% | -0.21 (-0.57 to +0.11) | 11/16 |
| 20 | `mc_diverse_1m` | 2.89% | -0.34 (-0.69 to -0.05) | 12/16 |
| 20 | `oracle` | 2.89% | -0.34 (-0.75 to +0.03) | 12/16 |
