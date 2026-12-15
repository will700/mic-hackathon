# Lamella dev / holdout split

_2026-12-15, Yoel. Source: `generate_splits.py` in this folder, run on the 169 lamella thumbnails. Status: agreed
split, changed once on 15 Dec (see `docs/decisions.md`)._

Experiments run on `dev`. `holdout` is kept for a final check the team agrees on, so that the number we report is
not one we tuned towards.

| | Images | Clusters | 8-bit | 16-bit |
|---|---|---|---|---|
| `dev` (5 grouped folds in `dev_folds`) | 132 | 42 | 113 | 19 |
| `holdout` | 37 | 15 | 28 | 9 |

```python
import json
split = json.load(open("shared/splits/lamella_split.json"))
dev_ids = set(split["dev"])
folds = split["dev_folds"]
```

## How it is built

The 169 images are frames from about 57 milling sequences, and frames from one sequence are near-identical
(`docs/notes/2026-12-15-lamella-first-numbers.md`). The script groups images whose 64×48 thumbnails correlate at
r ≥ 0.85 and keeps each group on one side, split separately for 8-bit and 16-bit images. It never reads `key.csv`.
Cluster `c03` (15 frames) is kept in dev, because it would otherwise be 29% of the holdout.

## What the holdout has already been used for

It is not untouched. Before the split existed (15 Dec, 13:48 UK), three analyses ran on all 169 images and scored
against the key:

- the first numbers in `docs/notes/2026-12-15-lamella-first-numbers.md`;
- the texture check, 6 variants (`docs/notes/2026-12-15-lamella-texture-check.md`);
- a first run of `workspaces/will/disagreement-patches/lamella_patches.py` (its note reports only the later dev run).

Nothing was fitted to the key in any of them. Results computed before the 15 Dec change used the earlier 117-image
dev set, which is a subset of the current one.

## Vesicles and placenta

There is no split: only 5 vesicle tomograms and 2 placenta volumes have ground truth. Scoring against them is fine.
Don't point an automated search loop at them.
