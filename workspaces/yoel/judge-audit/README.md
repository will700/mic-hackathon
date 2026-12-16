# Judge audit, unified eval suite, and Judge v6

_2026-12-16, Yoel with Gemini._ Full findings and before/after table: `docs/notes/2026-12-16-judge-audit-and-v6.md`.

## Files
- **`judge_v6.py`**: upgraded drop-in judge (`judge_v6`, `judge_v6_no_models`), passes `maskcheck check-judge` and 27/27 torture tests (determinism, permutation invariance, RGB/16-bit/odd/empty/duplicate edge cases).
- **`eval_suite.py`**: unified leakage-free evaluation & torture harness across all 3 datasets (strictly locks out the 37 lamella holdout images; deterministic slot shuffling; sequence-grouped bootstrap CIs).
- **`diag_lamella.py`**: forensic diagnostic of 8-bit vs 16-bit image statistics, `-1e9` crack cliffs, and mask topology on 132 dev images.
- **`exp_lamella_look.py`**: disciplined Lamella experiment lab strictly on Fred's 65-image `look` half (21 sequences); `check` half (67 images) kept clean for one-shot confirmation.
- **`exp_3d_lab.py`** & **`exp_placenta_image.py`**: 3D Active-Region LOO-STAPLE and Placenta Image-Coupled Soft Dice benchmarks (zero label tuning).
- **`exp_onemask_lab.py`**: 1-mask & 2-mask Lamella (strict 5-fold sequence OOF CV) and 3D soft-probability error-map comparisons.
- **`ws_staple_full_bench.py`** & **`ws_ref_25d_staple.py`**: workstation scripts queued in `shared/compute/requests/yoel-*.req`.
