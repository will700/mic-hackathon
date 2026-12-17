# Objective 4B Follow-Up: 8-Seed SynapseNet Closed-Loop with Zero-NN Judge v6 (18 Sealed Real-GT Vols)

Runtime: `7551s` | Device: `cuda` | Seeds: `[0, 1, 2, 3, 4, 5, 6, 7]` | Smoke: `False`

| Budget K | Strategy | Sealed Real-GT Dice | Gain vs M0 | Δ vs Random (95% vol CI) | Worst-Quartile Dice | Picked Stream Dice |
|---:|---|---:|---:|---|---:|---:|
| 3 | `base` | 0.6729 | +0.0000 | — | 0.7169 | 0.0000 |
| 3 | `random` | 0.6883 | +0.0154 | — | 0.7271 | 0.7362 |
| 3 | `arrival` | 0.6930 | +0.0201 | +0.0048 (-0.0003 to +0.0105) | 0.7291 | 0.7364 |
| 3 | `mc_worst_3d` | 0.7488 | +0.0759 | +0.0606 (-0.0072 to +0.1312) | 0.7286 | 0.2702 |
| 3 | `mc_v6_worst` | 0.7489 | +0.0760 | +0.0606 (-0.0073 to +0.1314) | 0.7291 | 0.2702 |
| 3 | `oracle` | 0.7493 | +0.0763 | +0.0610 (-0.0059 to +0.1314) | 0.7274 | 0.2683 |
| 5 | `base` | 0.6729 | +0.0000 | — | 0.7169 | 0.0000 |
| 5 | `random` | 0.7005 | +0.0276 | — | 0.7364 | 0.7307 |
| 5 | `arrival` | 0.7104 | +0.0375 | +0.0099 (-0.0018 to +0.0239) | 0.7378 | 0.7337 |
| 5 | `mc_worst_3d` | 0.7584 | +0.0854 | +0.0579 (-0.0029 to +0.1209) | 0.7387 | 0.4428 |
| 5 | `mc_v6_worst` | 0.7594 | +0.0865 | +0.0590 (-0.0018 to +0.1222) | 0.7393 | 0.4442 |
| 5 | `oracle` | 0.7590 | +0.0861 | +0.0585 (-0.0015 to +0.1219) | 0.7383 | 0.4364 |

## Breakdown: Broken-Base Volumes vs Working-Base Volumes
- **K=3** (`broken` base Dice < 0.2: 0 vols []; `working`: 18 vols):
  - `base`: broken=nan, working=0.6729
  - `random`: broken=nan, working=0.6883
  - `mc_worst_3d`: broken=nan, working=0.7488
  - `mc_v6_worst`: broken=nan, working=0.7489
  - `oracle`: broken=nan, working=0.7493
- **K=5** (`broken` base Dice < 0.2: 0 vols []; `working`: 18 vols):
  - `base`: broken=nan, working=0.6729
  - `random`: broken=nan, working=0.7005
  - `mc_worst_3d`: broken=nan, working=0.7584
  - `mc_v6_worst`: broken=nan, working=0.7594
  - `oracle`: broken=nan, working=0.7590

Sanity audit: `all_passed=True`.
