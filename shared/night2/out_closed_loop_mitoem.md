# AFTER_PRIMARY GPU #3: Closed-Loop Active Retraining on MitoEM Mitochondria (Real Labels, 8 Held-Out Test Vols, 6 Tissues)

Runtime: `4140s` | Device: `cuda` | Smoke: `False`

| Budget K | Strategy | Sealed Real-GT Dice | Gain vs M0 | Δ vs Random (95% vol CI) | Worst-Quartile Dice | Picked Stream Dice |
|---:|---|---:|---:|---|---:|---:|
| 3 | `base` | 0.5763 | +0.0000 | — | 0.4584 | 0.0000 |
| 3 | `random` | 0.6700 | +0.0937 | — | 0.5431 | 0.5355 |
| 3 | `arrival` | 0.6711 | +0.0948 | +0.0011 (-0.0292 to +0.0388) | 0.5692 | 0.5214 |
| 3 | `mc_worst_3d` | 0.6865 | +0.1103 | +0.0166 (-0.0164 to +0.0573) | 0.5840 | 0.3055 |
| 3 | `oracle` | 0.6891 | +0.1128 | +0.0191 (-0.0405 to +0.0992) | 0.5764 | 0.2269 |
| 5 | `base` | 0.5763 | +0.0000 | — | 0.4584 | 0.0000 |
| 5 | `random` | 0.6988 | +0.1225 | — | 0.6042 | 0.5544 |
| 5 | `arrival` | 0.7218 | +0.1455 | +0.0230 (-0.0165 to +0.0777) | 0.6084 | 0.5059 |
| 5 | `mc_worst_3d` | 0.7315 | +0.1552 | +0.0327 (-0.0197 to +0.1152) | 0.6253 | 0.3816 |
| 5 | `oracle` | 0.7246 | +0.1483 | +0.0258 (-0.0086 to +0.0745) | 0.6057 | 0.3361 |

Sanity audit: `all_passed=True`.
