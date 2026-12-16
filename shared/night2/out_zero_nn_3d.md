# Tracks Z1 & Z2: 100% Zero-NN 3D Judging (Placenta 3–5m, Placenta 1–2m, Vesicles 1–2m)

Runtime: `2052.0s` | Smoke: `False` | Zero ONNX weights, zero GT in screening.

## Track Z1 & Z2a: Zero-NN Placenta (3–5 Masks & 1–2 Masks)

**Sealed screening (5 vols) selected:** Z1 winner = `avg_rank_gmm_fitw`, Z2a winner = `fit_self`.

### Z1: Placenta 3–5 Masks (Weightless Spearman Order)
| Split | Method | k=3 | k=4 | k=5 |
|---|---|---:|---:|---:|
| sealed | `baseline_med_dice` | 0.700 | 0.551 | 0.720 |
| sealed | `fitw_vote_1third` | 0.667 | 0.760 | 0.885 |
| sealed | `unsupervised_gmm_scan` | 0.750 | 0.815 | 0.823 |
| sealed | `fused_fitw_gmm` | 0.812 | 0.830 | 0.835 |
| sealed | `avg_rank_gmm_fitw` | 0.773 | 0.840 | 0.899 |
| **labelled (locked single-shot)** | **`baseline_med_dice`** | **0.469** | **0.697** | **0.670** |
| **labelled (locked single-shot)** | **`avg_rank_gmm_fitw`** | **0.054** | **0.605** | **0.665** |

### Z2a: Placenta 1–2 Masks (Weightless Ranking + 6-Metric Error Map)
- `sealed` `fit_self`: 1-mask Spearman = **0.859**, 2-mask pair acc = **85.3%**
- `sealed` `unsupervised_gmm_scan`: 1-mask Spearman = **0.830**, 2-mask pair acc = **86.7%**
- `sealed` `gmm_plus_physics`: 1-mask Spearman = **0.799**, 2-mask pair acc = **86.2%**
    sealed:fit_self_map      | AP=0.204 (  2.0x) | AUC=0.768 | R@1/2/5/10= 0.4/ 1.0/ 4.7/14.4% (OR10=19.0%) | Red>=0.5: A=15.2% P=20.5% R=28.9% F1=0.226 | Top3=34.7% | 0.43s
    sealed:gmm_map           | AP=0.499 (  5.1x) | AUC=0.857 | R@1/2/5/10= 6.3/12.5/30.0/52.1% (OR10=62.5%) | Red>=0.5: A=26.1% P=31.3% R=77.8% F1=0.435 | Top3=61.3% | 0.00s
- `labelled (locked)` `fit_self`: 1-mask Spearman = **0.287**, 2-mask pair acc = **60.2%**
    labelled (locked):fit_self_map | AP=0.236 (  1.2x) | AUC=0.581 | R@1/2/5/10= 0.7/ 1.2/ 2.4/ 5.2% (OR10=11.5%) | Red>=0.5: A=34.4% P=22.1% R=32.9% F1=0.239 | Top3=65.0% | 0.46s
    labelled (locked):gmm_map | AP=0.245 (  1.3x) | AUC=0.524 | R@1/2/5/10= 2.6/ 4.3/ 7.7/12.4% (OR10=24.6%) | Red>=0.5: A=53.7% P=19.0% R=53.9% F1=0.277 | Top3=70.0% | 0.00s

## Track Z2b: Zero-NN Vesicles 1–2 Masks (Glynn et al. PMC12296509 + tq.py #4 Physics)

| Feature | Sealed 1m Spearman (14 vols) | Sealed 2m Pair Acc | Labelled 1m Spearman (5 real-GT vols) | Labelled 2m Pair Acc |
|---|---:|---:|---:|---:|
| `hull_sphericity` | 0.148 | 55.1% | **0.048** | **50.0%** |
| `bilayer_thick_err` | 0.510 | 66.0% | **0.061** | **56.4%** |
| `xy_diam_score` | 0.355 | 62.6% | **0.090** | **52.1%** |
| `merged_solidity` | 0.071 | 52.2% | **0.304** | **62.9%** |
| `z_continuity` | -0.114 | 45.3% | **0.033** | **51.4%** |
| `dark_contrast` | 0.590 | 72.6% | **0.157** | **55.0%** |
| `physics_composite` | 0.490 | 69.0% | **0.243** | **60.0%** |

**Weightless 1-Mask Vesicle Physics Error Map (`eval_errormaps.py`):**
-   sealed:ves_phys_map      | AP=0.103 ( 28.2x) | AUC=0.635 | R@1/2/5/10=21.9/28.0/30.7/34.4% (OR10=34.4%) | Red>=0.5: A= 0.4% P=15.8% R=17.1% F1=0.158 | Top3=29.2% | 5.54s
-   labelled:ves_phys_map    | AP=0.104 ( 38.4x) | AUC=0.631 | R@1/2/5/10=23.2/26.3/29.9/33.6% (OR10=33.6%) | Red>=0.5: A= 0.3% P=16.3% R=16.6% F1=0.157 | Top3=31.7% | 6.26s

