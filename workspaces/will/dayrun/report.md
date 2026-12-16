# Day-run checks against true quality

_Written by `evaluate.py`. Spot = AUROC for the worst quarter (higher better, 0.5 luck); rank = Spearman inside a case; 95% intervals, each sequence or volume once._

## Lamella, corrected mask first among the 4 given (per image / per sequence; bar energy_l1 61% / 50%)

_132 cases, 42 groups, 528 masks_

| check | value |
|---|---|
| e3_ens_dice | 32% / 27% (16% to 39%) |
| sam2_amg_bf | 29% / 32% (21% to 45%) |
| microsam_lo_prm_iou | 27% / 28% (17% to 40%) |

## Lamella, spot the worst quarter of the 3 given models (bars: agreement 0.93, loose pieces 0.84, image-only 0.73)

_132 cases, 42 groups, 396 masks_

| check | value |
|---|---|
| e3_ens_dice | 0.79 (0.62 to 0.91) |
| sam2_amg_bf | 0.78 (0.66 to 0.88) |
| microsam_lo_prm_iou | 0.28 (0.17 to 0.43) |

## Lamella, our 8 models + 3 given (pool of 11), spot

_132 cases, 42 groups, 1452 masks_

| check | value |
|---|---|
| e3_ens_dice | 0.93 (0.85 to 0.98) |
| sam2_amg_bf | 0.72 (0.57 to 0.86) |
| microsam_lo_prm_iou | 0.59 (0.46 to 0.73) |

## Vesicles, given candidates (truth = vote; in report_final.md the real label), spot

_42 cases, 42 groups, 336 masks_

| check | value |
|---|---|
| e3_ens_dice | 0.72 (0.66 to 0.78) |
| sam2_amg_bf | 0.49 (0.43 to 0.54) |
| microsam_lo_prm_iou | 0.32 (0.27 to 0.36) |

## Vesicles, given candidates, rank inside a volume

_42 cases, 42 groups, 336 masks_

| check | value |
|---|---|
| e3_ens_dice | 0.72 (0.67 to 0.76) |
| sam2_amg_bf | 0.18 (0.10 to 0.25) |
| microsam_lo_prm_iou | -0.17 (-0.21 to -0.13) |

## Placenta, given candidates (truth = vote; in report_final.md the real label), spot

_16 cases, 16 groups, 160 masks_

| check | value |
|---|---|
| e3_ens_dice | 0.83 (0.70 to 0.93) |
| sam2_amg_bf | 0.69 (0.61 to 0.79) |
| microsam_lo_prm_iou | 0.51 (0.44 to 0.61) |

## Placenta, given candidates, rank inside a volume

_16 cases, 16 groups, 160 masks_

| check | value |
|---|---|
| e3_ens_dice | 0.82 (0.65 to 0.95) |
| sam2_amg_bf | 0.71 (0.60 to 0.80) |
| microsam_lo_prm_iou | 0.24 (0.04 to 0.42) |

## Vesicles, our 11 models, spot

_42 cases, 42 groups, 462 masks_

| check | value |
|---|---|
| e3_ens_dice | 0.95 (0.92 to 0.98) |
| microsam_lo_prm_iou | 0.91 (0.87 to 0.95) |
| sam2_amg_bf | 0.78 (0.69 to 0.85) |

## Placenta, our 11 models, spot

_16 cases, 16 groups, 176 masks_

| check | value |
|---|---|
| e3_ens_dice | 0.98 (0.96 to 1.00) |
| sam2_amg_bf | 0.94 (0.86 to 1.00) |
| microsam_lo_prm_iou | 0.65 (0.46 to 0.83) |

## SynapseNet, our models (real labels), spot

_55 cases, 55 groups, 605 masks_

| check | value |
|---|---|
| e3_ens_dice | 0.98 (0.95 to 1.00) |
| microsam_lo_prm_iou | 0.97 (0.93 to 1.00) |
| e8_ref_agree | 0.94 (0.89 to 0.97) |
| sam2_amg_bf | 0.88 (0.84 to 0.91) |
