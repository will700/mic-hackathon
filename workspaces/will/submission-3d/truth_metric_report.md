# Does the 3D order score depend on how true quality is measured? (`truth_metric_check.py`)

Judge version 5's order of the given masks, scored against six ways of measuring each mask's true quality with the real label.

## placenta: 2 labelled volumes

| True quality measured by | Judge's order against it (each volume) | Mean | Judge's first pick is the best by this measure | Same order as Dice gives | Same best mask as Dice |
|---|---|---|---|---|---|
| Dice | 0.89, 0.96 | **0.93** | 1 of 2 | 1.00 | 2 of 2 |
| IoU | 0.89, 0.96 | **0.93** | 1 of 2 | 1.00 | 2 of 2 |
| precision | -0.50, -0.45 | **-0.47** | 0 of 2 | -0.28 | 0 of 2 |
| recall | 0.99, 0.82 | **0.90** | 2 of 2 | 0.80 | 1 of 2 |
| surface Dice | 0.21, 0.46 | **0.34** | 1 of 2 | 0.50 | 1 of 2 |
| object F1 | 0.06, -0.17 | **-0.06** | 0 of 2 | -0.07 | 0 of 2 |

## vesicle: 5 labelled volumes

| True quality measured by | Judge's order against it (each volume) | Mean | Judge's first pick is the best by this measure | Same order as Dice gives | Same best mask as Dice |
|---|---|---|---|---|---|
| Dice | 0.89, 0.77, 0.90, 0.93, 0.98 | **0.89** | 2 of 5 | 1.00 | 5 of 5 |
| IoU | 0.89, 0.77, 0.90, 0.93, 0.98 | **0.89** | 2 of 5 | 1.00 | 5 of 5 |
| precision | 0.45, 0.20, 0.27, 0.21, 0.16 | **0.26** | 4 of 5 | 0.12 | 2 of 5 |
| recall | -0.08, 0.25, 0.09, 0.33, 0.23 | **0.16** | 0 of 5 | 0.33 | 1 of 5 |
| surface Dice | 0.78, 0.90, 0.83, 0.96, 0.90 | **0.87** | 2 of 5 | 0.89 | 3 of 5 |
| object F1 | 0.22, -0.24, 0.12, 0.05, 0.57 | **0.14** | 0 of 5 | 0.41 | 2 of 5 |

