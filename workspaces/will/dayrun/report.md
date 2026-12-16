# Day-run checks against true quality

_Written by `evaluate.py`. Spot = AUROC for the worst quarter (higher better, 0.5 luck); rank = Spearman inside a case; 95% intervals, each sequence or volume once._

## Lamella, corrected mask first among the 4 given (per image / per sequence; bar energy_l1 61% / 50%)

_132 cases, 42 groups, 528 masks_

| check | value |
|---|---|
| microsam_lo_amg_pur | 30% / 26% (19% to 35%) |
| sam2_amg_bf | 29% / 32% (21% to 45%) |
| microsam_lo_prm_iou | 27% / 28% (17% to 40%) |
| microsam_lo_amg_bf | 26% / 21% (14% to 31%) |
| sam2_amg_pur | 17% / 19% (11% to 29%) |

## Lamella, spot the worst quarter of the 3 given models (bars: agreement 0.93, loose pieces 0.84, image-only 0.73)

_132 cases, 42 groups, 396 masks_

| check | value |
|---|---|
| sam2_amg_bf | 0.78 (0.66 to 0.88) |
| sam2_amg_pur | 0.66 (0.54 to 0.76) |
| microsam_lo_amg_pur | 0.62 (0.50 to 0.72) |
| microsam_lo_amg_bf | 0.40 (0.30 to 0.50) |
| microsam_lo_prm_iou | 0.28 (0.17 to 0.43) |

## Lamella, our 8 models + 3 given (pool of 11), spot

_132 cases, 42 groups, 1452 masks_

| check | value |
|---|---|
| sam2_amg_pur | 0.85 (0.78 to 0.92) |
| microsam_lo_amg_pur | 0.79 (0.74 to 0.86) |
| sam2_amg_bf | 0.72 (0.57 to 0.86) |
| microsam_lo_prm_iou | 0.59 (0.46 to 0.73) |
| microsam_lo_amg_bf | 0.27 (0.18 to 0.35) |

## Vesicles, given candidates (truth = vote; in report_final.md the real label), spot

_42 cases, 42 groups, 336 masks_

| check | value |
|---|---|
| sam2_amg_pur | 0.60 (0.56 to 0.66) |
| microsam_lo_amg_pur | 0.55 (0.51 to 0.60) |
| microsam_lo_amg_bf | 0.50 (0.46 to 0.54) |
| sam2_amg_bf | 0.49 (0.43 to 0.54) |
| microsam_lo_prm_iou | 0.32 (0.27 to 0.36) |

## Vesicles, given candidates, rank inside a volume

_42 cases, 42 groups, 336 masks_

| check | value |
|---|---|
| microsam_lo_amg_bf | 0.18 (0.10 to 0.25) |
| sam2_amg_bf | 0.18 (0.10 to 0.25) |
| microsam_lo_amg_pur | 0.11 (0.05 to 0.16) |
| sam2_amg_pur | 0.10 (0.05 to 0.15) |
| microsam_lo_prm_iou | -0.17 (-0.21 to -0.13) |

## Placenta, given candidates (truth = vote; in report_final.md the real label), spot

_16 cases, 16 groups, 160 masks_

| check | value |
|---|---|
| sam2_amg_pur | 0.71 (0.65 to 0.78) |
| microsam_lo_amg_pur | 0.69 (0.64 to 0.76) |
| sam2_amg_bf | 0.69 (0.61 to 0.79) |
| microsam_lo_amg_bf | 0.52 (0.43 to 0.62) |
| microsam_lo_prm_iou | 0.51 (0.44 to 0.61) |

## Placenta, given candidates, rank inside a volume

_16 cases, 16 groups, 160 masks_

| check | value |
|---|---|
| sam2_amg_bf | 0.71 (0.60 to 0.80) |
| sam2_amg_pur | 0.70 (0.60 to 0.80) |
| microsam_lo_amg_pur | 0.60 (0.51 to 0.69) |
| microsam_lo_prm_iou | 0.24 (0.04 to 0.42) |
| microsam_lo_amg_bf | 0.07 (-0.14 to 0.28) |

## Vesicles, our 11 models, spot

_42 cases, 42 groups, 462 masks_

| check | value |
|---|---|
| microsam_lo_prm_iou | 0.91 (0.87 to 0.95) |
| microsam_lo_amg_bf | 0.85 (0.77 to 0.91) |
| sam2_amg_bf | 0.78 (0.69 to 0.85) |
| sam2_amg_pur | 0.17 (0.10 to 0.25) |
| microsam_lo_amg_pur | 0.16 (0.09 to 0.24) |

## Placenta, our 11 models, spot

_16 cases, 16 groups, 176 masks_

| check | value |
|---|---|
| sam2_amg_bf | 0.94 (0.86 to 1.00) |
| microsam_lo_amg_pur | 0.75 (0.64 to 0.89) |
| sam2_amg_pur | 0.71 (0.56 to 0.91) |
| microsam_lo_amg_bf | 0.69 (0.45 to 0.89) |
| microsam_lo_prm_iou | 0.65 (0.46 to 0.83) |

## SynapseNet, our models (real labels), spot

_55 cases, 55 groups, 605 masks_

| check | value |
|---|---|
| microsam_lo_prm_iou | 0.97 (0.93 to 1.00) |
| microsam_lo_amg_bf | 0.90 (0.85 to 0.93) |
| sam2_amg_bf | 0.88 (0.84 to 0.91) |
| sam2_amg_pur | 0.47 (0.42 to 0.52) |
| microsam_lo_amg_pur | 0.32 (0.26 to 0.40) |
