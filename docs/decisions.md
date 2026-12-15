# Decisions log

Append-only. Newest at the bottom. See CLAUDE.md for the format and rules.

## 2026-12-15: Repo is the team's shared memory
- **Who:** Will
- **Decision:** Every teammate's Claude records decisions in this file and keeps "Current state" in CLAUDE.md up to date, then pushes straight away.
- **Why:** The four of us each use our own Claude, and they don't share memory, so the repo has to carry the context between them.
- **Affects:** everyone

## 2026-12-15: Challenge 1.8, segmentation quality assessment without ground truth
- **Who:** Will (team decision)
- **Decision:** We're doing challenge 1.8 (Darrow, Basham, Kirkland; Rosalind Franklin Institute). The goal is to assess the quality of 3D/2D microscopy segmentations automatically without ground truth, rank the predictions for each tomogram or image, produce quality metrics and spatial error maps, and give a strategy for deciding which regions need expert review.
- **Why:** Chosen by the team.
- **Affects:** everyone

## 2026-12-15: Data lives in data/, never committed
- **Who:** Will
- **Decision:** Datasets go in `data/{cryoet,placenta,fibsem}/` and are git-ignored (`data/`, `*.zip`). Each person downloads them from Zenodo (see `data/README` section in README.md).
- **Why:** About 14 GB in total, far too big for git.
- **Affects:** everyone
