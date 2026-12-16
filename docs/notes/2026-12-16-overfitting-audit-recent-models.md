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
  - **Update 2026-12-16 22:36 UTC (Will with Gemini, `workspaces/will/audit-checks/report_judge100_own.md` & `report_cpu_audit.md`):** Done (1 seed × 5 folds, `img` and `set` modes). Confirms the audit: Mode `img` collapses to chance when `model_1`–`model_3` are replaced by our own 8 trained models (**19.5% img / 21.6% seq** vs 3 random own models, chance 25%; **0.470 AUROC / 49.6% pairwise** on own 8 alone; **0.323 AUROC** on given 3 models alone). Mode `set` drops to **48.6% img / 46.0% seq** vs 3 random own models (an upper bound since own masks are 2× upsampled) and **0.589 AUROC / 72.5% pairwise** on own 8 alone — well below Judge v6's weight-free 1-mask 5-check physical score (**0.891 AUROC / 75.0% pairwise / 0.627 Spearman** on the same 1,056 own masks, verified in `report_cpu_audit.md` along with Judge v6 placenta across all 20 given + 11 own volumes). So `judge100` must stay strictly scoped to the organisers' 4-mask lamella question (never general model grading).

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

## 3. Yoel: Judge v6 scorecard (`docs/notes/2026-12-16-judge-audit-and-v6.md`, `workspaces/yoel/judge-audit/judge_v6.py`)

Added 2026-12-16, 17:35 (Fred's independent check of `exp_lamella_look.py`, `exp_placenta_image.py`, and `exp_onemask_lab.py`):

- **Clean / genuinely verified:**
  - Vesicles Active-Region LOO-STAPLE (`0.892 -> 0.976` given; `0.736 -> 0.857` across all 47 volumes on our 11 own models; `0.716 -> 0.787` on the 5 real-label volumes): zero fitted parameters, confirmed out-of-sample on Will's workstation.
  - Lamella 16-bit (`24.1% -> 70.4%` per sequence): developed on Fred's 65-image `look` half and confirmed once on the untouched 67-image `check` half (`14.8% -> 63.0%` per sequence); the 37 locked holdout images stay 100% untouched.
- **One genuine leak on the scorecard (must be fixed before presenting):**
  1. **`Lamella 1-mask Error Map Recall: 96.6%` is in-sample.** `exp_onemask_lab.py:250-294` scores `lam_l_s0` (trained on the proofread masks of all 132 `dev` images) on those exact same 132 `dev` images. The script's own comment (`line 250`) flags this, yet `96.6%` appears on `judge_v6_scorecard.png` under *"LEAK-FREE"*. Recompute `1 - P_ref` using Will's out-of-fold E6c models before reporting it. (Vesicle `99.5%` and placenta `42.3%` error-map recalls *are* out-of-sample.)
- **Three soft-overfitting / missing-check caveats:**
  2. **Lamella 8-bit dropped on Fred's untouched `check` half (`70.9% -> 59.3%` per sequence; `2026-12-16-judge-audit-and-v6.md:42`):** headline `+4.5` points combines a big 16-bit jump with an 8-bit drop.
  3. **Placenta (`0.927 -> 0.939`):** `exp_placenta_image.py` chose the `0.75 / 0.25` blend and `0.75 / 0.15` core thresholds while looking at the 2 labelled volumes (`WL011` up `0.890 -> 0.976`, `WL019` down `0.963 -> 0.902`). Needs verification on the other 18 unlabelled volumes, our 11 own models, and outside data (SynapseNet / MitoEM).
  4. **Lamella 1-mask AUROC (`0.739 -> 0.887`):** scaling uses clean 5-fold sequence-grouped CV, but selecting which 5 of 11 checks to keep (`exp_onemask_lab.py:312-332`) was done on all 132 `dev` images, and `cut = np.quantile(accs, 0.25)` (`line 308`) is computed in-sample.
  5. **Missing E22/E23 own-model Accept bad-rate check:** the scorecard does not test whether Judge v6's `Accept`/`Reject` verdicts hold on our own trained models.
  6. **3–4 mask 3D fallback (`0.500` on vesicles):** Judge v6 falls back to plain agreement for `n = 3–4` masks, whereas Fred's fewer-masks result and Will's E36 (58 volumes) show the reference model (or average rank with agreement) beats agreement for 2–5 masks.

## 4. Already clean or explicitly flagged by owners

- **Will's deployed references (`workspaces/will/dayrun/reference/`):** `E17` fixed the 3D calibration leak (`loop`-trained reference, `sealed` cut-offs); `reference/README.md` already warns never to score `lam_l_s0` (trained on all 132 `dev` images) or `{ves,pla}_u2d_s0` on their training data.
- **Yoel's `model-page/` and `lab-learns/`:** both READMEs already note explicitly that their lamella rules were chosen while looking at the 132 `dev` images and are therefore slightly optimistic.
