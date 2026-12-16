# Judge audit, unified eval suite, and Judge v6

_2026-12-16, Yoel with Gemini._ Full findings and before/after table: `docs/notes/2026-12-16-judge-audit-and-v6.md`.

## Files
- **`judge_v6.py`**: upgraded drop-in judge (`judge_v6`, `judge_v6_no_models`), passes 4/4 `maskcheck check-judge`, 27/27 torture tests, permutation invariance, and `0/255` exact-copy invariance (includes E40/E47 content dedup, E41/E46/E53 3–5 mask 3D avg-rank, deduped placenta ≥1/3 vote `0.957`, E42 border-band, 8-bit `erode_r=0`, `LARGE` guard).
- **`eval_suite.py`**: unified leakage-free evaluation & torture harness across all 3 datasets (strictly locks out the 37 lamella holdout images; deterministic slot shuffling; sequence-grouped bootstrap CIs).
- **`eval_errormaps.py`**: 6-metric balanced, game-proof error-map evaluation suite (PR-AUC / AP + Enrichment, AUROC, raw & Oracle-Normalized Recall@1/2/5/10%, App `map >= 0.5` Red Area/Precision/Recall/F1, and Top-3 connected-component Hit Rate; strictly respects `look`/`check` & locks out all 37 lamella holdout images).
- **`diag_lamella.py`**: forensic diagnostic of 8-bit vs 16-bit image statistics, `-1e9` crack cliffs, and mask topology on 132 dev images.
- **`exp_lamella_look.py`**: disciplined Lamella experiment lab strictly on Fred's 65-image `look` half (21 sequences); `check` half (67 images) kept clean for one-shot confirmation.
- **`exp_3d_lab.py`** & **`exp_placenta_image.py`**: 3D Active-Region LOO-STAPLE and Placenta Image-Coupled Soft Dice benchmarks (zero label tuning).
- **`exp_onemask_lab.py`**: 1-mask & 2-mask Lamella (strict 5-fold sequence OOF CV) and 3D soft-probability error-map comparisons.
- **`ws_staple_full_bench.py`** & **`ws_ref_25d_staple.py`**: workstation scripts queued in `shared/compute/requests/yoel-*.req`.
