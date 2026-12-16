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
