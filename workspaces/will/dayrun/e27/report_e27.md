# E27: a general judge with no object settings (spot = AUROC worst quarter; order = Spearman inside a volume; 95% by redrawing volumes or sequences)

| dataset   |   units |   masks | judge                          | spot                | order               |
|:----------|--------:|--------:|:-------------------------------|:--------------------|:--------------------|
| synapse   |      55 |     440 | 1 mask (fixed scales)          | 0.91 (0.87 to 0.94) | 0.80 (0.75 to 0.84) |
| synapse   |      55 |     440 | 1 mask (batch-relative, as D8) | 0.93 (0.89 to 0.97) | 0.83 (0.80 to 0.86) |
| synapse   |      55 |     440 | 3 masks (2 others)             | 0.86 (0.81 to 0.92) | 0.40 (0.33 to 0.47) |
| synapse   |      55 |     440 | all masks (7 others)           | 0.97 (0.94 to 0.99) | 0.47 (0.42 to 0.52) |
| mito      |      21 |     168 | 1 mask (fixed scales)          | 0.75 (0.63 to 0.86) | 0.37 (0.21 to 0.54) |
| mito      |      21 |     168 | 1 mask (batch-relative, as D8) | 0.79 (0.68 to 0.89) | 0.50 (0.37 to 0.64) |
| mito      |      21 |     168 | 3 masks (2 others)             | 0.79 (0.68 to 0.91) | 0.37 (0.26 to 0.49) |
| mito      |      21 |     168 | all masks (7 others)           | 0.83 (0.73 to 0.93) | 0.51 (0.35 to 0.65) |
| lamella   |      42 |    1452 | 1 mask (fixed scales)          | 0.88 (0.84 to 0.92) | 0.75 (0.71 to 0.79) |
| lamella   |      42 |    1452 | 1 mask (batch-relative, as D8) | 0.92 (0.88 to 0.96) | 0.83 (0.80 to 0.86) |
| lamella   |      42 |    1452 | 3 masks (2 others)             | 0.78 (0.70 to 0.83) | 0.37 (0.29 to 0.46) |
| lamella   |      42 |    1452 | all masks (10 others)          | 0.84 (0.77 to 0.89) | 0.40 (0.28 to 0.53) |
| placenta  |      18 |     198 | 1 mask (fixed scales)          | 0.89 (0.79 to 0.98) | 0.62 (0.45 to 0.78) |
| placenta  |      18 |     198 | 1 mask (batch-relative, as D8) | 0.88 (0.77 to 0.96) | 0.61 (0.39 to 0.78) |
| placenta  |      18 |     198 | 3 masks (2 others)             | 0.88 (0.79 to 0.96) | 0.43 (0.31 to 0.55) |
| placenta  |      18 |     198 | all masks (10 others)          | 0.98 (0.94 to 1.00) | 0.62 (0.47 to 0.73) |
| vesicle   |      47 |     517 | 1 mask (fixed scales)          | 0.91 (0.87 to 0.95) | 0.63 (0.54 to 0.71) |
| vesicle   |      47 |     517 | 1 mask (batch-relative, as D8) | 0.89 (0.84 to 0.94) | 0.60 (0.50 to 0.69) |
| vesicle   |      47 |     517 | 3 masks (2 others)             | 0.87 (0.83 to 0.90) | 0.54 (0.48 to 0.58) |
| vesicle   |      47 |     517 | all masks (10 others)          | 0.97 (0.95 to 0.98) | 0.74 (0.70 to 0.77) |

## The masks we were given, one at a time (the general one-mask score, fixed scales)

| given_masks                  |   units |   masks | spot                |   order |
|:-----------------------------|--------:|--------:|:--------------------|--------:|
| lamella                      |      42 |     396 | 0.84 (0.73 to 0.91) |    0.57 |
| vesicle (loop+sealed, vote)  |      42 |     336 | 0.49 (0.44 to 0.54) |    0.06 |
| vesicle (labelled, vote)     |       5 |      40 | 0.45 (0.32 to 0.59) |    0.1  |
| placenta (loop+sealed, vote) |      16 |     160 | 0.65 (0.58 to 0.73) |    0.24 |
| placenta (labelled, vote)    |       2 |      20 | 0.39 (0.33 to 0.39) |   -0.33 |