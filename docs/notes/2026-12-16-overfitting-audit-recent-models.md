# Independent overfitting check on recent models (16 Dec afternoon)

2026-12-16, Fred. Source: code inspection of `workspaces/will/judge100/`, `workspaces/will/dayrun/reference/`, `workspaces/yoel/judge-audit/`, `workspaces/yoel/lab-learns/`, and `workspaces/yoel/model-page/`. Status: complete for current code; action items flagged to Will and Yoel in `AGENTS.md`.

No single script leaks across lamella milling sequences or opens the 37 locked holdout images, and 3D training stays off the labelled volumes; the real overfitting risks are repeated selection on the same 132 dev images and 5+2 labelled volumes, fixed-model leakage in `judge100`, and an unrun own-model check in `ws_ref_25d_staple.py`.

## 1. Will: `workspaces/will/judge100/` (`learned_pick.py`, `compare.py`)

- **Clean:** reads only the 132 `dev` images in `shared/splits/lamella_split.json` (never the 37 holdout images); asserts no milling sequence crosses the 5 grouped folds (`learned_pick.py:35`); shuffles the 4 mask slots every training step (`learned_pick.py:89`); includes a `mask`-only control to catch human drawing style.
- **Overfitting risks found:**
  1. **Selection across all 132 `dev` images with no untouched check half:** `compare.py` scores 3 modes (`mask`, `img`, `set`) × 3 combinations (`learned`, `learned + one-piece`, `z(e) + z(l)`) on all 132 `dev` images, on top of 137+ earlier runs on the same 132 images. Fred uses a separate 65 look / 67 check half split (`workspaces/fred/failures/split.csv`); `judge100` does not. Any iteration on architecture, pooling width, crop size or epochs using the 5-fold CV number will bias that score high.
  2. **Overfitting to the 3 fixed given models (`model_1`–`model_3`) and this annotator:** even if `mask`-only is weak, `set` mode sees the same 3 model families against one proofreader across 33 training sequences per fold. It can learn the systematic quirks of `model_1`–`model_3` rather than general segmentation quality.
- **Checks requested (Will):**
  - Keep `judge100` to its fixed 3 runs (no hyperparameter search on all 132 `dev` images), or hold back an untouched check half (for example Fred's 67-image check half in `workspaces/fred/failures/split.csv` or 1–2 untouched `dev` folds) before making any change to the model or mix.
  - Before adopting `learned_pick` into the judge, score its fold models on candidates from our own 8 trained lamella models (not just the 3 given models) to verify it generalises beyond `model_1`–`model_3`.

## 2. Yoel: `workspaces/yoel/judge-audit/` (`ws_ref_25d_staple.py`, `ws_staple_full_bench.py`)

- **Clean:** `ws_ref_25d_staple.py` trains strictly on `loop` volumes (`lines 207–230`) using STAPLE/mean soft targets of given masks (no ground-truth labels), and evaluates out-of-sample on `sealed`. `ws_staple_full_bench.py` has no trained weights and checks our 11 own trained models as well as given masks.
- **Overfitting / evaluation gaps found in `ws_ref_25d_staple.py`:**
  1. **Scoring 4 variants on the 5+2 labelled volumes (`lines 242–271`):** the script prints `Hard1x`, `Soft1x`, `TTA4-Soft`, and `TTA4-Soft+Thick` directly on `labelled`, and hard-codes the `0.05` vesicle thickness penalty already tuned in E25 (`line 259`). Per `workspaces/will/dayrun/STATE.md:28` ("Labelled 3D volumes have been looked at several times: no new choices from them"), picking the best of 4 variants or choosing `u25d_staple` over `u2d_s0` on those 5+2 volumes risks overfitting them.
  2. **Missing own-model E22 Accept check:** the docstring (`line 14`) promises *"plus E22 own-model Accept bad-rate vs u2d_s0"*, and `line 250` records `source == "own"` rows to CSV, but `lines 263–271` filter `dg = df[df.source == "given"]` and never compute own-model ranking or E22 Accept bad-rate. Because `u2d_s0` failed E22 on own-model vesicle masks (33–39% bad accepted), adopting `u25d_staple` without running E22 on own-model masks risks the same failure.
  3. **In-sample bad-quarter threshold (`line 268`):** `bad = dg.q < dg.q.quantile(0.25)` computes the bad line on the evaluation split itself rather than the leave-one-out `evaluate.fair_line` fixed in Will's 16 Dec 15:00 audit.
- **Checks requested (Yoel):**
  - Lock a single scoring variant of `u25d_staple` on `sealed` only before reading the `labelled` row.
  - Run the own-model ranking and E22 Accept bad-rate check (using `evaluate.fair_line`, not in-sample `quantile(0.25)`) plus outside transfer (SynapseNet) before adopting `u25d_staple` into the app.
  - For `ws_staple_full_bench.py`, do not tune `bg_cap` (`line 39`) on the 5+2 labelled volumes, and check 2- and 3-mask draws against the reference model (`shared/test-queue/open/1-with-2-to-5-given-3d-masks-does.md`).

## 3. Already clean or explicitly flagged by owners

- **Will's deployed references (`workspaces/will/dayrun/reference/`):** `E17` fixed the 3D calibration leak (`loop`-trained reference, `sealed` cut-offs); `reference/README.md` already warns never to score `lam_l_s0` (trained on all 132 `dev` images) or `{ves,pla}_u2d_s0` on their training data.
- **Yoel's `model-page/` and `lab-learns/`:** both READMEs already note explicitly that their lamella rules were chosen while looking at the 132 `dev` images and are therefore slightly optimistic.
