# Locked holdout splits (anti-overfitting guardrail)

This folder defines the canonical dev / locked-holdout splits for Challenge 1.8.
**Rule (`AGENTS.md` and `docs/decisions.md`):** do not tune, select models, inspect errors, or run automated search loops against any locked holdout set until the team agrees to unlock a final evaluation checkpoint.

## What is locked

| Dataset | Dev (free to iterate on) | Locked holdout (DO NOT TOUCH yet) | Notes |
|---|---|---|---|
| **Lamella (`data/fibsem/`)** | **117 images** (`dev`, 41 clusters, 5 group-CV folds in `lamella_split.json`) | **52 images** (`holdout`, 16 clusters in `lamella_split.json`) | Grouped by visual similarity (Pearson $r \ge 0.85$ on 64×48 thumbnails) because the 169 images come from ~57 milling sequences (0 mixed bit depths or pixel sizes). Built without reading `key.csv`. |
| **Vesicles (`data/cryoet/`)** | 42 unlabelled tomograms + synthetic corruptions | **All 5 GT tomograms:** `008`, `020`, `024`, `030`, `042` | Too few real GT cases to tune on; keep strictly for zero-tuning milestone validation. |
| **Placenta (`data/placenta/`)** | 18 unlabelled volumes + synthetic corruptions | **Both GT volumes:** `WL011`, `WL019` | Too few real GT cases to tune on; keep strictly for zero-tuning milestone validation. |
| **External source (organisers' rule)** | — | Zenodo `21804785` | Never download, match against, or train on it. |

## Usage

```python
import json
split = json.load(open("shared/splits/lamella_split.json"))
dev_ids = set(split["dev"])            # 117 images — safe for experiments
folds = split["dev_folds"]             # 5 group-stratified CV folds inside dev
# holdout_ids = set(split["holdout"])  # 52 images — LOCKED, do not evaluate yet
```

Also enforce **slot-order and filename blindness** in every evaluation harness: shuffle candidate order per case and strip slot letters (`A..D`) and filenames (in Lamella, slot `A` is proofread 34.9% of the time by uneven shuffle).
