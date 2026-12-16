# Does the 3D order score depend on how true quality is measured? (`truth_metric_check.py`)

Draft 3D CSV order (and judge version 5 raw scores) scored against overlap, anisotropic boundary (interior faces only), HD95, filled-vesicle and 1-to-1 instance metrics on the 7 labelled volumes.

## placenta: 2 labelled volumes

| True quality measured by | CSV order (each volume) | Mean CSV | Mean raw judge | CSV #1 is best | Same order as Dice | Same best as Dice |
|---|---|---|---|---|---|---|
| Dice | 0.89, 0.96 | **0.92** | 0.93 | 1 of 2 | 1.00 | 2 of 2 |
| IoU | 0.89, 0.96 | **0.92** | 0.93 | 1 of 2 | 1.00 | 2 of 2 |
| precision | -0.50, -0.45 | **-0.47** | -0.47 | 0 of 2 | -0.28 | 0 of 2 |
| recall | 0.98, 0.81 | **0.90** | 0.90 | 2 of 2 | 0.80 | 1 of 2 |
| surface Dice (interior) | 0.11, 0.52 | **0.32** | 0.32 | 1 of 2 | 0.35 | 1 of 2 |
| -HD95 | 0.47, -0.16 | **0.16** | 0.16 | 0 of 2 | 0.01 | 0 of 2 |
| 1-to-1 component F1 (>=10 vox) | -0.28, -0.40 | **-0.34** | -0.34 | 0 of 2 | -0.20 | 0 of 2 |

## vesicle: 5 labelled volumes

| True quality measured by | CSV order (each volume) | Mean CSV | Mean raw judge | CSV #1 is best | Same order as Dice | Same best as Dice |
|---|---|---|---|---|---|---|
| Dice | 0.86, 0.74, 0.86, 0.95, 0.98 | **0.88** | 0.89 | 2 of 5 | 1.00 | 5 of 5 |
| IoU | 0.86, 0.74, 0.86, 0.95, 0.98 | **0.88** | 0.89 | 2 of 5 | 1.00 | 5 of 5 |
| precision | 0.51, 0.25, 0.33, 0.15, 0.16 | **0.28** | 0.26 | 4 of 5 | 0.12 | 2 of 5 |
| recall | -0.13, 0.19, 0.04, 0.38, 0.23 | **0.14** | 0.16 | 0 of 5 | 0.33 | 1 of 5 |
| surface Dice (aniso) | 0.36, 0.86, 0.55, 0.71, 0.64 | **0.62** | 0.61 | 1 of 5 | 0.44 | 0 of 5 |
| -HD95 (aniso) | 0.05, 0.43, 0.18, 0.40, 0.19 | **0.25** | 0.25 | 1 of 5 | 0.14 | 0 of 5 |
| filled-vesicle Dice | 0.17, 0.19, 0.21, 0.40, 0.43 | **0.28** | 0.30 | 0 of 5 | 0.47 | 2 of 5 |
| 1-to-1 instance F1 | 0.24, 0.21, 0.36, 0.50, 0.57 | **0.38** | 0.40 | 0 of 5 | 0.63 | 2 of 5 |

