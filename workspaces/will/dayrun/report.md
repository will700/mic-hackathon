# Day-run checks against true quality

_Written by `evaluate.py`. Spot = AUROC for the worst quarter (higher better, 0.5 luck); rank = Spearman inside a case; 95% intervals, each sequence or volume once._

## Lamella, corrected mask first among the 4 given (per image / per sequence; bar energy_l1 61% / 50%)

_132 cases, 42 groups, 528 masks_

| check | value |
|---|---|
| e3_ens_unc | 33% / 32% (20% to 44%) |
| e2_s2_probe | 32% / 38% (27% to 49%) |
| e3_ens_dice | 32% / 27% (16% to 39%) |
| e3_ens_med | 32% / 24% (13% to 35%) |
| microsam_lo_amg_pur | 30% / 26% (19% to 35%) |
| sam2_prm_iou | 30% / 37% (24% to 50%) |
| e2_dino_probe | 29% / 21% (11% to 31%) |
| sam2_amg_bf | 29% / 32% (21% to 45%) |
| e2_s2_fisher | 27% / 26% (15% to 38%) |
| e4_rca_max | 27% / 26% (15% to 39%) |
| microsam_lo_prm_iou | 27% / 28% (17% to 40%) |
| microsam_prm_iou | 27% / 28% (17% to 40%) |
| microsam_lo_amg_bf | 26% / 21% (14% to 31%) |
| e3_ens_soft | 25% / 23% (11% to 34%) |
| microsam_amg_bf | 25% / 25% (25% to 25%) |
| sam2_amg_pur | 17% / 19% (11% to 29%) |
| e2_dino_fisher | 13% / 11% (4% to 21%) |
| e4_rca_mean | 11% / 15% (6% to 25%) |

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
| e2_s2_probe | 0.73 (0.63 to 0.82) |
| e2_dino_probe | 0.72 (0.63 to 0.80) |
| e3_ens_unc | 0.72 (0.60 to 0.83) |
| e3_ens_soft | 0.71 (0.56 to 0.84) |
| fit_tex | 0.70 (0.55 to 0.81) |
| shape_layer | 0.69 (0.56 to 0.79) |
| sam2_amg_pur | 0.66 (0.54 to 0.76) |
| cond_dark | 0.65 (0.49 to 0.80) |
| microsam_lo_amg_pur | 0.62 (0.50 to 0.72) |
| sam2_prm_iou | 0.61 (0.45 to 0.73) |
| fit_fisher | 0.60 (0.45 to 0.73) |
| fit_self | 0.58 (0.41 to 0.76) |
| e2_s2_fisher | 0.57 (0.42 to 0.73) |
| e4_rca_mean | 0.53 (0.38 to 0.69) |
| e2_dino_fisher | 0.50 (0.32 to 0.67) |
| microsam_amg_bf | 0.50 (0.50 to 0.50) |
| e4_rca_max | 0.47 (0.34 to 0.62) |
| microsam_lo_amg_bf | 0.40 (0.30 to 0.50) |
| microsam_lo_prm_iou | 0.28 (0.17 to 0.43) |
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
| e2_dino_probe | 0.79 (0.70 to 0.89) |
| e2_s2_probe | 0.79 (0.68 to 0.91) |
| e3_ens_unc | 0.79 (0.72 to 0.82) |
| microsam_lo_amg_pur | 0.79 (0.74 to 0.86) |
| fit_self | 0.77 (0.64 to 0.89) |
| cond_dark | 0.72 (0.60 to 0.80) |
| e2_dino_fisher | 0.72 (0.65 to 0.80) |
| e2_s2_fisher | 0.72 (0.64 to 0.80) |
| sam2_amg_bf | 0.72 (0.57 to 0.86) |
| sam2_prm_iou | 0.72 (0.56 to 0.87) |
| e4_rca_mean | 0.67 (0.57 to 0.73) |
| fit_fisher | 0.67 (0.57 to 0.74) |
| e4_rca_max | 0.64 (0.55 to 0.72) |
| microsam_lo_prm_iou | 0.59 (0.46 to 0.73) |
| microsam_prm_iou | 0.59 (0.46 to 0.73) |
| fit_tex | 0.56 (0.38 to 0.72) |
| microsam_amg_bf | 0.50 (0.50 to 0.50) |
| microsam_lo_amg_bf | 0.27 (0.18 to 0.35) |

## Vesicles, given candidates (truth = vote), spot

_42 cases, 42 groups, 336 masks_

| check | value |
|---|---|
| agree_median | 0.94 (0.93 to 0.96) |
| e3_ens_soft | 0.78 (0.74 to 0.83) |
| e3_ens_dice | 0.72 (0.66 to 0.78) |
| e3_ens_med | 0.65 (0.60 to 0.71) |
| sam2_amg_pur | 0.60 (0.56 to 0.66) |
| shape_zjump | 0.60 (0.55 to 0.66) |
| fit_edge | 0.58 (0.53 to 0.64) |
| microsam_lo_amg_pur | 0.55 (0.51 to 0.60) |
| one_mask_average | 0.54 (0.48 to 0.59) |
| cond_dark | 0.51 (0.48 to 0.55) |
| fit_fisher | 0.50 (0.46 to 0.55) |
| fit_self | 0.50 (0.45 to 0.54) |
| microsam_lo_amg_bf | 0.50 (0.46 to 0.54) |
| shape_frag | 0.50 (0.44 to 0.55) |
| sam2_amg_bf | 0.49 (0.43 to 0.54) |
| e2_s2_probe | 0.48 (0.42 to 0.53) |
| microsam_amg_bf | 0.47 (0.44 to 0.52) |
| e2_dino_probe | 0.46 (0.40 to 0.51) |
| fit_tex | 0.45 (0.40 to 0.50) |
| e3_ens_unc | 0.44 (0.38 to 0.49) |
| e2_s2_fisher | 0.41 (0.35 to 0.45) |
| sam2_prm_iou | 0.40 (0.36 to 0.45) |
| e2_dino_fisher | 0.39 (0.33 to 0.44) |
| microsam_lo_prm_iou | 0.32 (0.27 to 0.36) |
| microsam_prm_iou | 0.32 (0.27 to 0.36) |

## Vesicles, given candidates, rank inside a volume

_42 cases, 42 groups, 336 masks_

| check | value |
|---|---|
| agree_median | 0.93 (0.91 to 0.94) |
| e3_ens_dice | 0.72 (0.67 to 0.76) |
| e3_ens_soft | 0.65 (0.59 to 0.70) |
| e3_ens_med | 0.60 (0.54 to 0.65) |
| fit_fisher | 0.39 (0.30 to 0.47) |
| fit_edge | 0.32 (0.25 to 0.39) |
| shape_zjump | 0.19 (0.12 to 0.25) |
| microsam_lo_amg_bf | 0.18 (0.10 to 0.25) |
| sam2_amg_bf | 0.18 (0.10 to 0.25) |
| one_mask_average | 0.16 (0.10 to 0.23) |
| e2_s2_probe | 0.11 (0.03 to 0.18) |
| microsam_lo_amg_pur | 0.11 (0.05 to 0.16) |
| sam2_amg_pur | 0.10 (0.05 to 0.15) |
| shape_frag | 0.10 (0.06 to 0.16) |
| e2_dino_probe | 0.01 (-0.07 to 0.09) |
| fit_self | 0.01 (-0.10 to 0.12) |
| sam2_prm_iou | -0.02 (-0.07 to 0.03) |
| e2_dino_fisher | -0.16 (-0.21 to -0.11) |
| e2_s2_fisher | -0.16 (-0.22 to -0.11) |
| microsam_amg_bf | -0.16 (-0.31 to -0.04) |
| microsam_lo_prm_iou | -0.17 (-0.21 to -0.13) |
| microsam_prm_iou | -0.17 (-0.21 to -0.13) |
| cond_dark | -0.23 (-0.31 to -0.14) |
| fit_tex | -0.29 (-0.35 to -0.23) |
| e3_ens_unc | -0.32 (-0.38 to -0.25) |

## Placenta, given candidates (truth = vote), spot

_16 cases, 16 groups, 160 masks_

| check | value |
|---|---|
| agree_median | 0.85 (0.80 to 0.91) |
| e3_ens_dice | 0.83 (0.70 to 0.93) |
| e3_ens_med | 0.78 (0.67 to 0.88) |
| e3_ens_soft | 0.75 (0.63 to 0.87) |
| fit_self | 0.75 (0.69 to 0.83) |
| sam2_amg_pur | 0.71 (0.65 to 0.78) |
| sam2_prm_iou | 0.70 (0.59 to 0.82) |
| sam2_amg_bf | 0.69 (0.61 to 0.79) |
| one_mask_average | 0.69 (0.61 to 0.79) |
| e2_dino_fisher | 0.67 (0.56 to 0.79) |
| e2_dino_probe | 0.67 (0.58 to 0.77) |
| e2_s2_probe | 0.67 (0.57 to 0.77) |
| e2_s2_fisher | 0.66 (0.56 to 0.79) |
| fit_tex | 0.65 (0.56 to 0.75) |
| fit_fisher | 0.64 (0.51 to 0.77) |
| shape_frag | 0.63 (0.55 to 0.71) |
| fit_edge | 0.62 (0.56 to 0.71) |
| microsam_amg_pur | 0.58 (0.50 to 0.66) |
| shape_zjump | 0.57 (0.49 to 0.66) |
| microsam_amg_bf | 0.51 (0.42 to 0.60) |
| microsam_prm_iou | 0.51 (0.44 to 0.61) |
| e3_ens_unc | 0.33 (0.26 to 0.39) |
| cond_dark | 0.30 (0.23 to 0.38) |

## Placenta, given candidates, rank inside a volume

_16 cases, 16 groups, 160 masks_

| check | value |
|---|---|
| e3_ens_med | 0.83 (0.67 to 0.94) |
| e3_ens_dice | 0.82 (0.65 to 0.95) |
| fit_self | 0.81 (0.72 to 0.87) |
| e3_ens_soft | 0.77 (0.55 to 0.92) |
| fit_tex | 0.75 (0.61 to 0.85) |
| e2_s2_fisher | 0.72 (0.56 to 0.85) |
| sam2_amg_bf | 0.71 (0.60 to 0.80) |
| sam2_amg_pur | 0.70 (0.60 to 0.80) |
| agree_median | 0.66 (0.58 to 0.74) |
| e2_dino_fisher | 0.66 (0.51 to 0.78) |
| sam2_prm_iou | 0.53 (0.31 to 0.71) |
| e2_s2_probe | 0.51 (0.37 to 0.63) |
| fit_fisher | 0.48 (0.33 to 0.61) |
| e2_dino_probe | 0.47 (0.33 to 0.60) |
| one_mask_average | 0.44 (0.30 to 0.57) |
| fit_edge | 0.34 (0.21 to 0.46) |
| microsam_amg_pur | 0.32 (0.12 to 0.51) |
| microsam_prm_iou | 0.24 (0.04 to 0.42) |
| shape_zjump | 0.06 (-0.10 to 0.20) |
| shape_frag | 0.02 (-0.09 to 0.13) |
| microsam_amg_bf | -0.09 (-0.34 to 0.17) |
| e3_ens_unc | -0.29 (-0.49 to -0.08) |
| cond_dark | -0.46 (-0.60 to -0.30) |

## Vesicles, our 11 models, spot

_42 cases, 42 groups, 462 masks_

| check | value |
|---|---|
| e3_ens_med | 0.97 (0.95 to 0.99) |
| e3_ens_dice | 0.95 (0.92 to 0.98) |
| microsam_lo_prm_iou | 0.91 (0.87 to 0.95) |
| microsam_prm_iou | 0.91 (0.87 to 0.95) |
| shape_frag | 0.90 (0.86 to 0.94) |
| e3_ens_soft | 0.89 (0.80 to 0.96) |
| e2_dino_fisher | 0.87 (0.82 to 0.92) |
| sam2_prm_iou | 0.86 (0.78 to 0.94) |
| e2_s2_fisher | 0.85 (0.77 to 0.91) |
| microsam_lo_amg_bf | 0.85 (0.77 to 0.91) |
| e2_s2_probe | 0.84 (0.77 to 0.89) |
| e2_dino_probe | 0.82 (0.75 to 0.88) |
| fit_tex | 0.80 (0.72 to 0.86) |
| one_mask_average | 0.79 (0.71 to 0.85) |
| sam2_amg_bf | 0.78 (0.69 to 0.85) |
| fit_edge | 0.77 (0.67 to 0.86) |
| fit_fisher | 0.75 (0.65 to 0.83) |
| fit_self | 0.61 (0.53 to 0.69) |
| e3_ens_unc | 0.54 (0.37 to 0.64) |
| microsam_amg_bf | 0.49 (0.43 to 0.54) |
| cond_dark | 0.46 (0.36 to 0.56) |
| shape_zjump | 0.38 (0.22 to 0.49) |
| sam2_amg_pur | 0.17 (0.10 to 0.25) |
| microsam_lo_amg_pur | 0.16 (0.09 to 0.24) |

## Placenta, our 11 models, spot

_16 cases, 16 groups, 176 masks_

| check | value |
|---|---|
| e3_ens_dice | 0.98 (0.96 to 1.00) |
| e3_ens_med | 0.98 (0.94 to 1.00) |
| e2_s2_probe | 0.97 (0.92 to 1.00) |
| e2_dino_probe | 0.96 (0.90 to 1.00) |
| e3_ens_soft | 0.95 (0.87 to 1.00) |
| sam2_amg_bf | 0.94 (0.86 to 1.00) |
| e2_dino_fisher | 0.93 (0.86 to 0.99) |
| one_mask_average | 0.91 (0.78 to 0.99) |
| sam2_prm_iou | 0.89 (0.79 to 0.97) |
| e2_s2_fisher | 0.88 (0.79 to 0.95) |
| fit_self | 0.88 (0.75 to 0.97) |
| fit_fisher | 0.83 (0.63 to 0.99) |
| cond_dark | 0.80 (0.65 to 0.92) |
| shape_frag | 0.77 (0.61 to 0.87) |
| shape_zjump | 0.77 (0.64 to 0.96) |
| e3_ens_unc | 0.73 (0.53 to 0.87) |
| fit_edge | 0.71 (0.58 to 0.98) |
| sam2_amg_pur | 0.71 (0.56 to 0.91) |
| microsam_prm_iou | 0.65 (0.46 to 0.83) |
| fit_tex | 0.56 (0.40 to 0.68) |
| microsam_amg_pur | 0.54 (0.41 to 0.66) |
| microsam_amg_bf | 0.45 (0.24 to 0.63) |

## SynapseNet, our models (real labels), spot

_55 cases, 55 groups, 605 masks_

| check | value |
|---|---|
| e3_ens_med | 0.99 (0.97 to 1.00) |
| e3_ens_dice | 0.98 (0.95 to 1.00) |
| microsam_prm_iou | 0.97 (0.93 to 1.00) |
| sam2_prm_iou | 0.95 (0.88 to 0.99) |
| e3_ens_soft | 0.90 (0.84 to 0.97) |
| sam2_amg_bf | 0.88 (0.84 to 0.91) |
| microsam_amg_bf | 0.73 (0.67 to 0.79) |
| sam2_amg_pur | 0.47 (0.42 to 0.52) |
| e3_ens_unc | 0.20 (0.08 to 0.30) |
