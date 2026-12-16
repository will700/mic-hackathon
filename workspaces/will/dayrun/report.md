# Day-run checks against true quality

_Written by `evaluate.py`. Spot = AUROC for the worst quarter (higher better, 0.5 luck); rank = Spearman inside a case; 95% intervals, each sequence or volume once._

## Lamella, corrected mask first among the 4 given (per image / per sequence; bar energy_l1 61% / 50%)

_132 cases, 42 groups, 528 masks_

| check | value |
|---|---|
| e3_ens_unc | 33% / 32% (20% to 44%) |
| e3_ens_dice | 32% / 27% (16% to 39%) |
| e3_ens_med | 32% / 24% (13% to 35%) |
| e3_ens_soft | 25% / 23% (11% to 34%) |

## Lamella, spot the worst quarter of the 3 given models (bars: agreement 0.93, loose pieces 0.84, image-only 0.73)

_132 cases, 42 groups, 396 masks_

| check | value |
|---|---|
| e3_ens_dice | 0.79 (0.62 to 0.91) |
| e3_ens_med | 0.76 (0.61 to 0.87) |
| e3_ens_unc | 0.72 (0.60 to 0.83) |
| e3_ens_soft | 0.71 (0.56 to 0.84) |

## Lamella, our 8 models + 3 given (pool of 11), spot

_132 cases, 42 groups, 1452 masks_

| check | value |
|---|---|
| e3_ens_dice | 0.93 (0.85 to 0.98) |
| e3_ens_med | 0.93 (0.86 to 0.98) |
| e3_ens_soft | 0.88 (0.77 to 0.95) |
| e3_ens_unc | 0.79 (0.72 to 0.82) |

## Vesicles, given candidates (truth = vote; in report_final.md the real label), spot

_42 cases, 42 groups, 336 masks_

| check | value |
|---|---|
| e3_ens_soft | 0.78 (0.74 to 0.83) |
| e3_ens_dice | 0.72 (0.66 to 0.78) |
| e3sub_ens1_dice | 0.71 (0.65 to 0.78) |
| e3sub_ens3_dice | 0.71 (0.66 to 0.78) |
| e3sub_ens3_prob | 0.68 (0.63 to 0.75) |
| e3_ens_med | 0.65 (0.60 to 0.71) |
| e3_ens_unc | 0.44 (0.38 to 0.49) |

## Vesicles, given candidates, rank inside a volume

_42 cases, 42 groups, 336 masks_

| check | value |
|---|---|
| e3sub_ens1_dice | 0.73 (0.68 to 0.77) |
| e3sub_ens3_dice | 0.73 (0.68 to 0.77) |
| e3_ens_dice | 0.72 (0.67 to 0.76) |
| e3sub_ens3_prob | 0.67 (0.63 to 0.71) |
| e3_ens_soft | 0.65 (0.59 to 0.70) |
| e3_ens_med | 0.60 (0.54 to 0.65) |
| e3_ens_unc | -0.32 (-0.38 to -0.25) |

## Placenta, given candidates (truth = vote; in report_final.md the real label), spot

_16 cases, 16 groups, 160 masks_

| check | value |
|---|---|
| e3_ens_dice | 0.83 (0.70 to 0.93) |
| e3sub_ens3_dice | 0.80 (0.68 to 0.90) |
| e3sub_ens1_dice | 0.79 (0.67 to 0.90) |
| e3_ens_med | 0.78 (0.67 to 0.88) |
| e3sub_ens3_prob | 0.77 (0.65 to 0.88) |
| e3_ens_soft | 0.75 (0.63 to 0.87) |
| e3_ens_unc | 0.33 (0.26 to 0.39) |

## Placenta, given candidates, rank inside a volume

_16 cases, 16 groups, 160 masks_

| check | value |
|---|---|
| e3_ens_med | 0.83 (0.67 to 0.94) |
| e3_ens_dice | 0.82 (0.65 to 0.95) |
| e3sub_ens1_dice | 0.81 (0.63 to 0.94) |
| e3sub_ens3_dice | 0.81 (0.63 to 0.94) |
| e3sub_ens3_prob | 0.80 (0.63 to 0.93) |
| e3_ens_soft | 0.77 (0.55 to 0.92) |
| e3_ens_unc | -0.29 (-0.49 to -0.08) |

## Vesicles, our 11 models, spot

_42 cases, 42 groups, 462 masks_

| check | value |
|---|---|
| e3sub_ens3_prob | 0.98 (0.96 to 0.99) |
| e3_ens_med | 0.97 (0.95 to 0.99) |
| e3sub_ens1_dice | 0.96 (0.92 to 0.99) |
| e3sub_ens3_dice | 0.96 (0.92 to 0.99) |
| e3_ens_dice | 0.95 (0.92 to 0.98) |
| e3_ens_soft | 0.89 (0.80 to 0.96) |
| e3_ens_unc | 0.54 (0.37 to 0.64) |

## Placenta, our 11 models, spot

_16 cases, 16 groups, 176 masks_

| check | value |
|---|---|
| e3_ens_dice | 0.98 (0.96 to 1.00) |
| e3_ens_med | 0.98 (0.94 to 1.00) |
| e3sub_ens1_dice | 0.96 (0.88 to 1.00) |
| e3sub_ens3_dice | 0.96 (0.89 to 0.99) |
| e3sub_ens3_prob | 0.96 (0.90 to 0.99) |
| e3_ens_soft | 0.95 (0.87 to 1.00) |
| e3_ens_unc | 0.73 (0.53 to 0.87) |

## SynapseNet, our models (real labels), spot

_55 cases, 55 groups, 605 masks_

| check | value |
|---|---|
| e3_ens_med | 0.99 (0.97 to 1.00) |
| e3sub_ens3_prob | 0.99 (0.97 to 1.00) |
| e3_ens_dice | 0.98 (0.95 to 1.00) |
| e3sub_ens3_dice | 0.96 (0.92 to 0.99) |
| e3sub_ens1_dice | 0.94 (0.89 to 0.98) |
| e3_ens_soft | 0.90 (0.84 to 0.97) |
| e3_ens_unc | 0.20 (0.08 to 0.30) |
