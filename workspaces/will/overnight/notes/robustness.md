# Break test: the judge designs without the broken vesicle model (16 Dec, 00:23)

`design_no3dir/` (on the workstation only, not in git) is `design/` with every `u2d_3dir` mask removed, then `DESIGN_DIR=design_no3dir uv run designs.py`
and `compare.py` run there (copy `design/compare.py` in first). Rebuild in about 5 minutes.

| Job, other masks | by_job | one_check | flat | pillars | image_average |
|---|---|---|---|---|---|
| spot, 0 | **0.888** (0.83 to 0.93), level | 0.856, level | 0.833 | 0.836 | 0.776 |
| spot, 2 | **0.907**, level | 0.870 | 0.887, level | 0.887, level | 0.809 |
| spot, all | 0.946 (0.92 to 0.97), level; situation 0.949 best | 0.918 | 0.910 | 0.900 | 0.823 |
| pick, all (quality lost) | 0.0086, level | **0.0072** best | 0.0165 | 0.0161 | 0.0325 |

Vesicles alone, spot with one mask: by_job 0.78, image_average 0.65. So one vesicle mask is still judged beyond "hard image", but weakly.

## New random folds (16 Dec, 03:07; reserve list item 1)

`reseed.sh` (SEED=1, 2, 3): sequences and volumes reassigned to 5 folds at random, everything refitted (20 random groupings instead of 200).

| Seed | Spot, one mask: simplest level | Spot, several masks: simplest level | by_job / one_check / flat / pillars, several masks |
|---|---|---|---|
| 1 | one_check | by_job | 0.956 / 0.934 / 0.926 / 0.921 |
| 2 | one_check | by_job | 0.954 / 0.932 / 0.935 / 0.935 |
| 3 | flat | by_job | 0.951 / 0.938 / 0.936 / 0.932 |

On the loop folds a 2-to-3-check recipe keeps a small lead with several masks (0.02); on the held-back volumes one agreement check was level
with it (`final_look.md`), so the judge stays simple. Pillars are never better than a plain average.
