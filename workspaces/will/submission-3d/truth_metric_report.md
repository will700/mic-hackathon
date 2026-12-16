# Does the 3D order score depend on how true quality is measured? (`truth_metric_check.py`)

Draft 3D CSV order (Judge v6, and raw Judge v6 scores) scored against overlap, anisotropic boundary (interior faces only), HD95, filled-vesicle and 1-to-1 instance metrics on the 7 labelled volumes.

## placenta: 2 labelled volumes

| True quality measured by | CSV order (each volume) | Mean CSV | Mean raw judge | CSV #1 is best | Same order as Dice | Same best as Dice |
|---|---|---|---|---|---|---|
| Dice | 0.97, 0.90 | **0.94** | 0.94 | 2 of 2 | 1.00 | 2 of 2 |
| IoU | 0.97, 0.90 | **0.94** | 0.94 | 2 of 2 | 1.00 | 2 of 2 |
| precision | -0.27, -0.35 | **-0.31** | -0.31 | 0 of 2 | -0.28 | 0 of 2 |
| recall | 0.88, 0.75 | **0.81** | 0.82 | 1 of 2 | 0.80 | 1 of 2 |
| surface Dice (interior) | -0.07, 0.32 | **0.12** | 0.12 | 1 of 2 | 0.35 | 1 of 2 |
| -HD95 | 0.38, 0.15 | **0.26** | 0.26 | 0 of 2 | 0.01 | 0 of 2 |
| 1-to-1 component F1 (>=10 vox) | -0.22, -0.28 | **-0.25** | -0.25 | 0 of 2 | -0.20 | 0 of 2 |

## vesicle: 5 labelled volumes

| True quality measured by | CSV order (each volume) | Mean CSV | Mean raw judge | CSV #1 is best | Same order as Dice | Same best as Dice |
|---|---|---|---|---|---|---|
| Dice | 1.00, 0.95, 0.98, 1.00, 0.95 | **0.98** | 0.98 | 4 of 5 | 1.00 | 5 of 5 |
| IoU | 1.00, 0.95, 0.98, 1.00, 0.95 | **0.98** | 0.98 | 4 of 5 | 1.00 | 5 of 5 |
| precision | 0.09, 0.22, -0.24, 0.05, 0.11 | **0.05** | 0.05 | 2 of 5 | 0.12 | 2 of 5 |
| recall | 0.28, 0.25, 0.59, 0.50, 0.29 | **0.38** | 0.38 | 3 of 5 | 0.33 | 1 of 5 |
| surface Dice (aniso) | 0.19, 0.43, 0.52, 0.52, 0.52 | **0.44** | 0.44 | 0 of 5 | 0.44 | 0 of 5 |
| -HD95 (aniso) | 0.14, 0.02, 0.34, 0.29, 0.14 | **0.19** | 0.19 | 0 of 5 | 0.14 | 0 of 5 |
| filled-vesicle Dice | 0.55, 0.36, 0.67, 0.55, 0.50 | **0.52** | 0.52 | 3 of 5 | 0.47 | 2 of 5 |
| 1-to-1 instance F1 | 0.64, 0.48, 0.81, 0.67, 0.69 | **0.66** | 0.66 | 3 of 5 | 0.63 | 2 of 5 |

