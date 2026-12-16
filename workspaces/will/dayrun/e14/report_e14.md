# E14: a stricter reference (threshold chosen inside volume folds; given masks, truth = vote)

## placenta (16 volumes)

| threshold | order | spot |
|---|---|---|
| 5/10 | 0.808 | 0.788 |
| 6/10 | 0.796 | 0.779 |
| 7/10 | 0.784 | 0.765 |
| 8/10 | 0.755 | 0.746 |

- chosen in folds (by order): ['t5', 't5', 't5', 't5', 't5']; held-out order minus 0.5: +0.000 (+0.000 to +0.000)

## vesicle (42 volumes)

| threshold | order | spot |
|---|---|---|
| 5/10 | 0.724 | 0.708 |
| 6/10 | 0.733 | 0.714 |
| 7/10 | 0.749 | 0.719 |
| 8/10 | 0.751 | 0.724 |

- chosen in folds (by order): ['t7', 't8', 't8', 't7', 't8']; held-out order minus 0.5: +0.021 (-0.000 to +0.040)
