# E7: the reference check over training seeds and on damaged images (given 3D masks, one at a time; truth = vote; loop volumes, held-out half)

Order = Spearman inside a volume with true quality, averaged over volumes (95% interval over volumes). Seeds: mean, and the range of the three seeds.

## placenta (11 volumes)

| image | order, mean of seeds (95%) | seeds 0 / 1 / 2 |
|---|---|---|
| clean | 0.77 (0.51 to 0.96) | 0.77 / 0.77 / 0.77 |
| noise | 0.70 (0.40 to 0.90) | 0.70 / 0.71 / 0.69 |
| blur | 0.77 (0.51 to 0.95) | 0.77 / 0.77 / 0.77 |
| low_contrast | 0.74 (0.48 to 0.93) | 0.74 / 0.77 / 0.72 |
| dark | 0.71 (0.45 to 0.90) | 0.71 / 0.71 / 0.71 |

## vesicle (28 volumes)

| image | order, mean of seeds (95%) | seeds 0 / 1 / 2 |
|---|---|---|
| clean | 0.76 (0.71 to 0.80) | 0.75 / 0.77 / 0.75 |
| noise | 0.60 (0.54 to 0.66) | 0.61 / 0.59 / 0.59 |
| blur | 0.62 (0.55 to 0.68) | 0.63 / 0.61 / 0.61 |
| low_contrast | 0.75 (0.70 to 0.79) | 0.74 / 0.76 / 0.73 |
| dark | 0.71 (0.68 to 0.75) | 0.73 / 0.71 / 0.70 |
