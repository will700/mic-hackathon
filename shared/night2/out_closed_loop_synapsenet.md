# Objective 4B: Closed-Loop Active Retraining on 3D Cryo-ET SynapseNet (Real Ground Truth, 18 Sealed Vols)

Runtime: `1473s` | Device: `cuda` | Smoke: `False`

| Budget K | Strategy | Sealed Real-GT Dice | Gain vs M0 | Δ vs Random (95% vol CI) | Worst-Quartile Dice | Picked Stream Dice |
|---:|---|---:|---:|---|---:|---:|
| 3 | `base` | 0.6294 | +0.0000 | — | 0.7127 | 0.0000 |
| 3 | `random` | 0.6506 | +0.0211 | — | 0.7256 | 0.7295 |
| 3 | `arrival` | 0.6719 | +0.0425 | +0.0214 (-0.0008 to +0.0473) | 0.7310 | 0.6881 |
| 3 | `mc_worst_3d` | 0.7427 | +0.1133 | +0.0922 (-0.0138 to +0.2029) | 0.7196 | 0.0249 |
| 3 | `oracle` | 0.7429 | +0.1134 | +0.0923 (-0.0133 to +0.2030) | 0.7184 | 0.0249 |
| 5 | `base` | 0.6294 | +0.0000 | — | 0.7127 | 0.0000 |
| 5 | `random` | 0.6679 | +0.0385 | — | 0.7341 | 0.7060 |
| 5 | `arrival` | 0.6772 | +0.0477 | +0.0093 (-0.0032 to +0.0238) | 0.7390 | 0.7250 |
| 5 | `mc_worst_3d` | 0.7596 | +0.1302 | +0.0917 (-0.0000 to +0.1873) | 0.7408 | 0.2894 |
| 5 | `oracle` | 0.7587 | +0.1293 | +0.0908 (-0.0012 to +0.1867) | 0.7365 | 0.2815 |

Sanity audit: `all_passed=True`.
