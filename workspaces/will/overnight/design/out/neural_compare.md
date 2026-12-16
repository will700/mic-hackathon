### The heavy yardstick: one mask, spot the worst quarter (loop masks, out-of-fold)

| dataset   | judge                     |   auroc |    lo |    hi |   n_masks |   n_volumes |
|:----------|:--------------------------|--------:|------:|------:|----------:|------------:|
| vesicle   | neural (image + one mask) |   0.739 | 0.671 | 0.83  |       308 |          28 |
| vesicle   | flat                      |   0.832 | 0.756 | 0.899 |       308 |          28 |
| vesicle   | by_job                    |   0.848 | 0.788 | 0.916 |       308 |          28 |
| vesicle   | one_check                 |   0.858 | 0.793 | 0.925 |       308 |          28 |
| vesicle   | image_average             |   0.618 | 0.487 | 0.726 |       308 |          28 |
| placenta  | neural (image + one mask) |   0.981 | 0.912 | 1     |       121 |          11 |
| placenta  | flat                      |   0.988 | 0.932 | 1     |       121 |          11 |
| placenta  | by_job                    |   0.971 | 0.879 | 1     |       121 |          11 |
| placenta  | one_check                 |   0.88  | 0.714 | 0.989 |       121 |          11 |
| placenta  | image_average             |   0.83  | 0.566 | 0.914 |       121 |          11 |
| synapse   | neural (image + one mask) |   0.944 | 0.908 | 0.976 |       296 |          37 |
| synapse   | flat                      |   0.872 | 0.787 | 0.953 |       296 |          37 |
| synapse   | by_job                    |   0.95  | 0.904 | 0.989 |       296 |          37 |
| synapse   | one_check                 |   0.897 | 0.84  | 0.958 |       296 |          37 |
| synapse   | image_average             |   0.606 | 0.494 | 0.707 |       296 |          37 |
