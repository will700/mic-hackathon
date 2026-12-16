# E16: is the reference more than mask size? (order inside a volume, Spearman)

## Labelled volumes, real labels, deployed reference

| volume | size | reference |
|---|---|---|
| WL011 | +0.90 | +0.95 |
| WL019 | +0.57 | +0.96 |
| CryoET008 | +0.12 | +0.64 |
| CryoET020 | -0.07 | +0.71 |
| CryoET024 | +0.33 | +0.79 |
| CryoET030 | +0.31 | +0.81 |
| CryoET042 | +0.07 | +0.33 |

## Loop and sealed volumes, truth = vote, half-trained reference (mean over volumes, 95%)

| object | size | reference | reference minus size |
|---|---|---|---|
| placenta (16) | +0.70 | +0.81 | +0.10 (-0.13 to +0.30) |
| vesicle (42) | -0.08 | +0.73 | +0.80 (+0.74 to +0.86) |