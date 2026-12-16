# Day-run checks against true quality

_Written by `evaluate.py`. Spot = AUROC for the worst quarter (higher better, 0.5 luck); rank = Spearman inside a case; 95% intervals, each sequence or volume once._

## Vesicles, given candidates (truth = vote), spot

_5 cases, 5 groups, 40 masks_

| check | value |
|---|---|
| agree_median | 0.96 (0.90 to 1.00) |
| e3_ens_soft | 0.75 (0.56 to 0.92) |
| e3_ens_dice | 0.64 (0.51 to 0.84) |
| fit_self | 0.59 (0.45 to 0.69) |
| one_mask_average | 0.59 (0.45 to 0.69) |
| e2_s2_probe | 0.56 (0.48 to 0.74) |
| sam2_amg_bf | 0.52 (0.40 to 0.70) |

## Vesicles, given candidates, rank inside a volume

_5 cases, 5 groups, 40 masks_

| check | value |
|---|---|
| agree_median | 0.89 (0.82 to 0.94) |
| e3_ens_dice | 0.66 (0.53 to 0.75) |
| e3_ens_soft | 0.57 (0.41 to 0.72) |
| e2_s2_probe | 0.21 (-0.00 to 0.48) |
| sam2_amg_bf | 0.12 (0.00 to 0.24) |
| fit_self | -0.09 (-0.37 to 0.17) |
| one_mask_average | -0.09 (-0.37 to 0.17) |

## Placenta, given candidates (truth = vote), spot

_2 cases, 2 groups, 20 masks_

| check | value |
|---|---|
| e3_ens_dice | 0.89 (0.81 to 0.90) |
| e3_ens_soft | 0.84 (0.81 to 0.90) |
| agree_median | 0.79 (0.79 to 0.88) |
| sam2_amg_bf | 0.68 (0.62 to 0.88) |
| fit_self | 0.51 (0.51 to 0.69) |
| one_mask_average | 0.51 (0.51 to 0.69) |
| e2_s2_probe | 0.31 (0.24 to 0.44) |

## Placenta, given candidates, rank inside a volume

_2 cases, 2 groups, 20 masks_

| check | value |
|---|---|
| e3_ens_dice | 0.82 (volumes: 0.84, 0.80) |
| e3_ens_soft | 0.80 (volumes: 0.80, 0.80) |
| sam2_amg_bf | 0.60 (volumes: 0.41, 0.78) |
| agree_median | 0.57 (volumes: 0.57, 0.56) |
| fit_self | 0.38 (volumes: 0.24, 0.51) |
| one_mask_average | 0.38 (volumes: 0.24, 0.51) |
| e2_s2_probe | 0.07 (volumes: -0.20, 0.33) |

## Vesicles, our 11 models, spot

_5 cases, 5 groups, 55 masks_

| check | value |
|---|---|
| e3_ens_dice | 0.97 (0.93 to 1.00) |
| e3_ens_soft | 0.91 (0.87 to 1.00) |
| e2_s2_probe | 0.79 (0.58 to 0.95) |
| sam2_amg_bf | 0.65 (0.43 to 0.87) |
| fit_self | 0.36 (0.22 to 0.53) |
| one_mask_average | 0.36 (0.22 to 0.53) |

## Placenta, our 11 models, spot

_2 cases, 2 groups, 22 masks_

| check | value |
|---|---|
| e3_ens_dice | 0.98 (0.98 to 1.00) |
| e3_ens_soft | 0.85 (0.85 to 1.00) |
| fit_self | 0.81 (0.50 to 1.00) |
| one_mask_average | 0.81 (0.50 to 1.00) |
| e2_s2_probe | 0.74 (0.74 to 0.94) |
| sam2_amg_bf | 0.64 (0.64 to 1.00) |
