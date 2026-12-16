# Blind test: Claude ranks placenta masks by looking (`render.py`, `score.py`)

## WL011 and WL019: against the real labels

Order = rank correlation with the true Dice inside the volume. Lost = true Dice of the best mask minus true Dice of the pick (mean over a tied pick).

| Who ranks | Volume | Slices | Order | Picks the best mask | Lost |
|---|---|---|---|---|---|
| Claude, pictures only | WL011 | set 1 | 0.62 | yes | 0.000 |
| Claude, pictures only | WL019 | set 1 | 0.66 | yes | 0.000 |
| Claude, pictures only | WL011 | set 2 | 0.75 | no | 0.018 |
| Claude, pictures only | WL019 | set 2 | 0.35 | no | 0.046 |
| Claude, pictures and numbers | WL011 | set 1 | 0.56 | yes | 0.000 |
| Claude, pictures and numbers | WL019 | set 1 | 0.83 | yes | 0.000 |
| Claude, pictures and numbers | WL011 | set 2 | 0.85 | yes | 0.000 |
| Claude, pictures and numbers | WL019 | set 2 | 0.95 | yes | 0.000 |
| Judge version 5 | WL011 | whole volume | 0.89 | no | 0.023 |
| Median overlap with the others | WL011 | whole volume | 0.89 | no | 0.018 |
| Overlap with 'at least 3 of the others' | WL011 | whole volume | 0.99 | yes | 0.000 |
| Bigger mask is better | WL011 | whole volume | 0.90 | no | 0.023 |
| Judge version 5 | WL019 | whole volume | 0.96 | yes | 0.000 |
| Median overlap with the others | WL019 | whole volume | 0.39 | no | 0.048 |
| Overlap with 'at least 3 of the others' | WL019 | whole volume | 0.96 | yes | 0.000 |
| Bigger mask is better | WL019 | whole volume | 0.57 | no | 0.052 |

| Who ranks | Rankings | Mean order | Picks the best | Mean lost |
|---|---|---|---|---|
| Claude, pictures only | 4 | 0.60 | 2 of 4 | 0.016 |
| Claude, pictures and numbers | 4 | 0.80 | 4 of 4 | 0.000 |
| Judge version 5 | 2 | 0.93 | 1 of 2 | 0.012 |
| Median overlap with the others | 2 | 0.64 | 0 of 2 | 0.033 |
| Overlap with 'at least 3 of the others' | 2 | 0.98 | 2 of 2 | 0.000 |
| Bigger mask is better | 2 | 0.74 | 0 of 2 | 0.038 |

- WL011: the 4 Claude rankings agree with each other at 0.75 (mean pairwise rank correlation).

- WL019: the 4 Claude rankings agree with each other at 0.55 (mean pairwise rank correlation).

## WL006 and WL007: no label; eight masks mark 1 to 5% of the block and two mark 67 to 89%

| Volume | Claude's top pick (share of block it marks) | Judge version 5's top pick (share) | Claude's rank of the judge's pick | Judge's rank of Claude's pick | Claude's confidence |
|---|---|---|---|---|---|
| WL006 | 194 (89%) | 074 (86%) | 2 of 10 | 1 of 10 | medium; majority looked wrong against the scan |
| WL007 | 113 (5%) | 138 (84%) | 10 of 10 | 3 of 10 | low; could not settle whether the block is mostly tissue |
