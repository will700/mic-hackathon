# Which image conditions make segmentations wrong? (Fred's "shadows" finding, widened)

Findings: `docs/notes/2026-12-15-error-conditions.md`. Scored against the truth: lamella dev images (key) and the
7 labelled 3D volumes. No search loop, nothing tuned.

- `lamella_conditions.py` (`uv run lamella_conditions.py -j 32`, 15 s): per pixel error of each model against proofread,
  binned by local brightness, contrast, curtaining, noise, frame and border distance, position; plus image-level stats.
  Writes `data/_work/conditions/lamella.json`.
- `score_lamella.py` -> `results_lamella.md` (curves), `pervasive.py` -> `pervasive.md` (how many images and
  sequences), `image_level.py` -> `image_level.md` (between-image Spearman, sequence-resampled intervals; needs scipy:
  `uv run --with numpy --with scipy python image_level.py`).
- `examples.py`: pictures of the top images per effect, in `figs/`.
- `shared_errors.py`: does a dark or low-contrast flag catch the pixels all three models get wrong?
- `condition_vote.py`: a vote that trusts each model by condition, 5-fold CV -> `results_condition_vote.md`.
- `model_report.py`: retrain advice per mask source (`profile_case`, `report`), 2D or 3D, label-free or from corrections; `uv run model_report.py -j 32` validates on lamella -> `results_model_report.md`. `per_lam.py`: lamella paths.
- `conditions_3d.py vesicles|placenta` then `score_3d.py` -> `results_3d.md`; `placenta_joint.py`: darkness vs depth.
