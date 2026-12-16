# Day-run checks against true quality

_Written by `evaluate.py`. Spot = AUROC for the worst quarter (higher better, 0.5 luck); rank = Spearman inside a case; 95% intervals, each sequence or volume once._

## Lamella, corrected mask first among the 4 given (per image / per sequence; bar energy_l1 61% / 50%)

_132 cases, 42 groups, 528 masks_

| check | value |
|---|---|
| e3_ens_unc | 33% / 32% (20% to 44%) |
| e3_ens_dice | 32% / 27% (16% to 39%) |
| e3_ens_med | 32% / 24% (13% to 35%) |
| sam2_prm_iou | 30% / 37% (24% to 50%) |
| sam2_amg_bf | 29% / 32% (21% to 45%) |
| microsam_prm_iou | 27% / 28% (17% to 40%) |
| e3_ens_soft | 25% / 23% (11% to 34%) |
| microsam_amg_bf | 25% / 25% (25% to 25%) |
| sam2_amg_pur | 17% / 19% (11% to 29%) |

## Lamella, spot the worst quarter of the 3 given models (bars: agreement 0.93, loose pieces 0.84, image-only 0.73)

_132 cases, 42 groups, 396 masks_

| check | value |
|---|---|
| shape_frag | 0.84 (0.73 to 0.91) |
| one_mask_average | 0.81 (0.70 to 0.89) |
| e3_ens_dice | 0.79 (0.62 to 0.91) |
| sam2_amg_bf | 0.78 (0.66 to 0.88) |
| e3_ens_med | 0.76 (0.61 to 0.87) |
| fit_edge | 0.76 (0.64 to 0.86) |
| e3_ens_unc | 0.72 (0.60 to 0.83) |
| e3_ens_soft | 0.71 (0.56 to 0.84) |
| fit_tex | 0.70 (0.55 to 0.81) |
| shape_layer | 0.69 (0.56 to 0.79) |
| sam2_amg_pur | 0.66 (0.54 to 0.76) |
| cond_dark | 0.65 (0.49 to 0.80) |
| sam2_prm_iou | 0.61 (0.45 to 0.73) |
| fit_fisher | 0.60 (0.45 to 0.73) |
| fit_self | 0.58 (0.41 to 0.76) |
| microsam_amg_bf | 0.50 (0.50 to 0.50) |
| microsam_prm_iou | 0.28 (0.17 to 0.43) |

## Lamella, our 8 models + 3 given (pool of 11), spot

_132 cases, 42 groups, 1452 masks_

| check | value |
|---|---|
| e3_ens_dice | 0.93 (0.85 to 0.98) |
| e3_ens_med | 0.93 (0.86 to 0.98) |
| fit_edge | 0.91 (0.85 to 0.95) |
| one_mask_average | 0.89 (0.83 to 0.94) |
| e3_ens_soft | 0.88 (0.77 to 0.95) |
| shape_frag | 0.88 (0.83 to 0.92) |
| sam2_amg_pur | 0.85 (0.78 to 0.92) |
| shape_layer | 0.80 (0.75 to 0.86) |
| e3_ens_unc | 0.79 (0.72 to 0.82) |
| fit_self | 0.77 (0.64 to 0.89) |
| cond_dark | 0.72 (0.60 to 0.80) |
| sam2_amg_bf | 0.72 (0.57 to 0.86) |
| sam2_prm_iou | 0.72 (0.56 to 0.87) |
| fit_fisher | 0.67 (0.57 to 0.74) |
| microsam_prm_iou | 0.59 (0.46 to 0.73) |
| fit_tex | 0.56 (0.38 to 0.72) |
| microsam_amg_bf | 0.50 (0.50 to 0.50) |
