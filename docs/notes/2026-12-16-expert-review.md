# Independent expert review: weaknesses, verified bugs and prioritised fixes

_2026-12-16, Will with Antigravity (Gemini). Source: direct code, data, CSV, JSON and note audit across `shared/app/`, `workspaces/will/`, `workspaces/yoel/`, `workspaces/fred/`, `shared/splits/` and `docs/notes/`. Status: complete; no code modified yet._

A thorough technical, domain and hackathon-judging review of our judge, evaluation pipeline, 3D submission drafts, app and write-up materials, with concrete fixes ranked by impact before the 17 Dec submission deadline.

## What is genuinely strong (keep and highlight)

- **Empirical honesty and self-falsification:** discovering the planted-damage structure in 3D, auditing Day 1 findings from raw files, testing OOD on our own trained models (E22/E23/E34/E35), and testing on 3 external datasets (SynapseNet, MitoEM, nuclei).
- **Closing the operational loop:** `maskcheck` (`shared/app/`) is a real, local-first tool with inbox triage, sure-first + blind A/B review, 2D mask correction, Standard Webhooks, OpenAPI, Snakemake/Nextflow examples and `--wait` coding-agent integration.
- **Clear negative results:** showing when agreement fails (correlated errors on lamella; small $n \le 5$), that pillars add nothing in calculation (0/15 vs random groupings), and that ready-made segmenters (SAM2/micro-sam/DINOv2/RCA) fail on subtle near-GT masks.

---

## P0: Submission & correctness blockers (fix before 17 Dec)

### 1. 3D submission CSV bugs (`workspaces/will/submission-3d/`)
- **41 of 47 vesicle volumes (87%) have exact ties broken alphabetically by filename** (`make_csv.py:51`). Because `overnight_judge.py:91` takes the median pairwise Dice over 7 (odd) other masks, $D_{ij} = D_{ji}$ frequently produces identical floats (44 adjacent tie pairs across 41 volumes; 21 at ranks 2–3, 19 at ranks 3–4). On 4/4 tied labelled tomograms (`CryoET008, 020, 024, 030`), the tie is between a mild add-only mask (always higher true Dice) and a mild remove-only mask (always lower); alphabetical order hurt `CryoET008` (0.886 → 0.857) and `CryoET020` (0.767 → 0.738).
  - *Fix:* break exact ties using a continuous secondary score (e.g. mean pairwise Dice or soft-vote overlap), never `r["files"][i]`.
- **CRLF (`\r\n`) line endings in both draft CSVs** (`vesicle_ranking_draft.csv`: 377/377 CRLF; `placenta_ranking_draft.csv`: 201/201 CRLF, from Python `csv.writer` default). Linux scripts using `.strip("\n")` will fail to match filenames.
  - *Fix:* pass `lineterminator="\n"` in `make_csv.py:48`.
- **Byte-identical placenta pairs inflate each other's scores:** `WL011` `035=073` vouch for each other under `fit_self ** 4` and jump to #1 and #2 (`0.9091`), beating the truly best mask `039` (`gt_dice = 0.9119`, `judge = 0.8768`).
  - *Fix:* test collapsing exact byte-identical copies (distinct from E28's near-duplicate test) inside `weighted_vote`.
- **`WL006` and `WL007` (10% of placenta submission) remain unverified by eye** (`shared/test-queue/open/1-placenta-wl006-wl007-by-eye.md`), and `WL006` has a non-identical exact tie (`pred_074` vs `pred_194` both `0.90917637` because `fit_self ** 4` makes each the sole target of the other).
- **4 unresolved CSV format ambiguities** with organisers (1 combined file vs 2; top row = best vs bottom; basename vs relative path; include or exclude the 5/2 labelled ROIs), and `shared/app/` has no export in the organisers' single-column `file` format.

### 2. Open-source reproducibility blockers
- **No `LICENSE` file** in the repo root (organisers require open source) and **private GitHub repo**, which breaks `uv tool install` (`quick-start.md:32`) and unauthenticated ONNX fetches from `releases/download/judge-weights/` (`shared/app/mask_inbox/judge/models.py:11,53`).
- **`models.py:53` uses a 10 s timeout** for ~30 MB weight files (will fail silently on slow networks), and `onnxruntime` is hidden behind the optional `[models]` extra not shown in `quick-start.md:32`.
- **Static public demo (`shared/app/demo/`) is unpublished**, so judges have no zero-install link to click alongside the 2-minute video.
  - *Fix:* add MIT `LICENSE`, publish repo/weights cleanly, raise download timeout to 60 s with retry, and publish `shared/app/demo/` before submission.

### 3. Severe documentation-vs-code drift
- `shared/explorer/web/explain.json` and `docs/notes/2026-12-16-best-results-by-deliverable.md` still describe Judge v5 ("all 3D goes to Review", "reference model not switched on", "Fred's rule not in judge", "places sorted by size", old placeholder screenshots), while `shared/app/mask_inbox/judge/__init__.py` already ships Fred's one-piece rule, 3D Accept, ONNX reference models, the lamella reject `+5e-5` patch, sure-first + blind A/B review, and `--object other:NAME` (`general.py`, omitted entirely from Explain).
- `AGENTS.md:337` and `judge_with_reference.py:151` claim `"Placenta and lamella hold"`, contradicting `what-it-cannot-do.md:43-53` and `E23`/`E35` (lamella Accept broke: 45% bad on own models; 26–43% bad even on a 99% absolute line).
- Numbers disagree across docs: 60% vs 66% lamella top-1; 68%/5.9% vs 63%/4% lamella Accept; 5 vs 33 rejects; 137 vs ~150 vs 172 logged experiments.
  - *Fix:* reconcile all numbers in `best-results-by-deliverable.md`, `explain.json`, `what-it-cannot-do.md`, and `AGENTS.md` from one canonical commit of the shipped judge, and refresh Explain screenshots.

---

## P1: Verified code bugs & calibration failures in the shipped judge

1. **Accept checked on `max(overlaps)` instead of the #1-ranked mask** (`shared/app/mask_inbox/judge/__init__.py:124`, `judge_with_reference.py:116`): with 2 vesicle masks, E25's `-0.05` thickness penalty can rank thin mask B first while thick mask A's plain Dice triggers `accept` — accepting mask B even when its own Dice is below `lenient`.
   - *Fix:* check `overlaps[top]` where `top = argmax(rank_score)`.
2. **Rounding bug silently breaks lamella `balanced` and `lenient` Accept cuts** (`numbers.json:35-57`, `__init__.py:78,160`): `accept_from["balanced"] = 0.7143` rounds *up* above isotonic step `0.7142857` (skipping that step under `q >=`), and `lenient = 0.3462` rounds *up* above `0.3461538`. Meanwhile `reject_below = 0.0357` was patched with `+ 5e-5` in `__init__.py:78` and `judge_with_reference.py:89`, but not in `overnight_judge.py:83` or `cuts()` (`__init__.py:160`).
   - *Correction (16 Dec, E38):* **Keep the rounded `accept_from` values!** `calib_lamella.py:33` ran conformal risk control on `q >= t` with rounded `t`, so `0.7142857` and `0.3461538` were never admitted by the risk bound — unrounding them lets in unchecked steps with 29–65% bad masks (`workspaces/will/dayrun/e38/accept_rounding.py`). Only `reject_below` vs `cuts()` needs alignment.
   - *Update (16 Dec, E37–E40 & `948168c`):* Already acted on in `main`: (a) `make_csv.py` now writes Unix LF and breaks exact ties with `vote3` (vesicles 0.89 → 0.91); (b) E37 confirmed the `np.roll` wrap-around border term causes 0 change in corrected-first; (c) E40 confirmed deduplicating exact placenta copies raises `WL011` from 0.89 → 0.95; (d) `judge_with_reference_accept_small` now uses `@loop`; (e) `AGENTS.md` and `best-results-by-deliverable.md` reconciled.
3. **Degenerate 3D isotonic curves & contradictory Accept cuts (`numbers.json:60-183`):**
   - Vesicles (1–2 masks, N=14 sealed volumes): isotonic curve sits at `y = 0.5857` for all `Dice <= 0.766` (so Dice = 0 reports 58.6% good), and all three `dice_cuts` (`0.762, 0.758, 0.751`) sit *below* `0.766` — accepting masks in `cautious` mode while reporting 41.4% failure risk.
   - Placenta (1–2 masks, N=5 sealed volumes): duplicate `x = 0.8019` creates a jump `0.0 → 0.6`, and `lenient = 0.799 < 0.8019` accepts masks whose reported `quality` is `0.000`.
   - 3D 3+ masks (`__init__.py:94-96`): `accept_floor` is literally `min(tops)` with zero finite-sample margin, and **`cautious == balanced == lenient`** (the user's mode selector does nothing on 3D ≥3 masks).
   - *Fix:* either ship distinct mode thresholds with proper risk control (or hide/disable the mode control on 3D ≥3 masks) and default-gate auto-Accept behind lab calibration where OOD testing (E22/E23) showed 21–45% bad accepts.
4. **Periodic wrap-around border penalty in `energy`** (`checks.py:194`, `overnight_judge.py:54`): `np.roll` wraps top-to-bottom and left-to-right edges of the SEM image, counting phantom boundaries across opposite sides.
   - *Fix:* replace with sliced interior differences `lab[1:, :] != lab[:-1, :]` and `lab[:, 1:] != lab[:, :-1]`.
5. **Accidental `-1e9` stray-crack penalty in `energy`** (`checks.py:187-190`, `fred-lamella-failures.md:57-61`): whenever `< 20` agreed half-res crack pixels exist, any mask marking even 1 crack pixel receives `-1e9` per pixel, burying a mask that uniquely detects a real small crack (including `proofread` on `img_0067` and `img_0140`).
   - *Fix:* replace with an explicit, bounded prior or configurable rule rather than an accidental `-1e9` overflow.
6. **Product-vs-benchmark inversion on Lamella (E34, `AGENTS.md:369`):** `several_flat` ranks by `energy_l1` (optimized to spot a human-proofread mask among 3 models), but on real model-only pools (`given3`, `all8`) it loses 2.09% pixels (vs 2.58% random, 0.40% agreement) and puts the *worst* given model mask first in 39/132 images (vs 5/132 for agreement).
   - *Fix:* expose explicit mode or use agreement for model-only lab pools (`judge_with_reference_accept_agree`), and/or implement the 0.51 hybrid ranker (`team-call-roles-and-next-steps.md:62`) for the 4-mask benchmark.
7. **Other concrete bugs:**
   - `general.py:66`: `spacing or (1,) * img.ndim` crashes on NumPy array `spacing`, and `general.py:62` lacks `[1, 99]` percentile clipping before gradient.
   - `judging.py:372`: for 3+ masks, overwrites any custom judge's continuous `map` values with raw unweighted disagreement when computing `warm`/`sure`/heatmap levels.
   - `judging.py:157`: 4-bit class packing `<< 4 * k` overflows if `--object other` has >15 classes.
   - `__init__.py:150-154`: lamella 1–2 masks with model displays hand-crafted z-score beside U-Net pixel-agreement text (score and reason contradict).
   - `__init__.py:41-45, 83-86`: 2×2 block-mean on image vs `::2` stride on mask introduces a 0.5 px phase shift; odd-sized placenta volumes mismatch `ms` (cropped) vs `on` (uncropped); `__init__.py` and `models.py` crash on 3-channel RGB-stored greyscale lamella (handled in `overnight_judge.py:134`).
   - `models.py:109,117`: returns `bool` array for `map` instead of `float32`/`float16`.
   - `overnight_judge.py:181` & `judge_with_reference.py:96`: expose `cuts_by` instead of `cuts` (expected by `judging.py:70`).
   - `judge_with_reference_accept_small` (`judge_with_reference.py:202`): calls `_reference_only` without `@loop` (in-sample on sealed volumes).
   - **No standalone TIFF/MRC error maps exported** (`product-system-design.md:50` promises one map per mask, but `judging.py:401-406` only writes internal downsampled `masks.gz`).

---

## P1/P2: Scientific, microscopy-domain & evaluation weaknesses

### 1. Microscopy & domain physics gaps (crucial for the judging rubric)
- **Physical `spacing` is discarded** for all three built-in objects (`__init__.py:23-25, 135-154`), even though `readers.py` parses TIFF/MRC voxel sizes. Halving lamella resolution flips the top pick on 99/132 images (`what-it-cannot-do.md:36`).
- **3D references are 2D slice-by-slice U-Nets** (`models.py:86-95`), blind to Z-context and missing-wedge elongation in cryo-ET.
- **Shipped 3+ mask 3D judges use almost no domain physics:** vesicles ignore image pixels entirely (`several_deep`), and `physics` is `None`.
- **Broken one-mask physics heuristics (`checks.py`, `numbers.json`):**
  - `shape_zjump` has `sign = -1.0` on vesicles (`numbers.json:340`), actively **rewarding** Z-discontinuity.
  - `shape_rough` scales as $N^{1/3}$ with vesicle count $N$, penalizing tomograms with more/fewer vesicles than the median.
  - `shape_thick` measures raw 2D slice pixels (no physical units, biased near sphere poles); `shape_frame` hardcodes 10 px and penalizes 85%-full placenta; `fit_self` collapses on vesicles (median Dice `0.0019`, noisy z-scores).
  - Lamella 1-mask shipped judge averages 10 checks (`AUROC 0.74` ≈ image-only control `0.73`) instead of `shape_frag` alone (`0.84`).
- **16-bit lamella collapse (26%/seq) unhandled:** `several_flat` still auto-accepts/rejects 16-bit lamella instead of routing to Review.

### 2. Evaluation integrity, metric sensitivity & leakage risks
- **Biologically meaningful 3D metrics collapse:** scoring `vesicle_ranking_draft.csv` against `data/_web/cryoet/index.json` ground-truth metrics drops mean Spearman from **0.89** (hollow-shell Dice) to **0.30** (filled-vesicle 3D Dice) and **0.24** (vesicle instance detection F1) — because remove-only masks break rings open and miss 40% of vesicles (`CryoET008` #1 pick `pred_356` has `obj_rec = 0.604`, while #3 `pred_293` has `obj_rec = 1.000`). Placenta drops to **0.34** (surface Dice) and **-0.06** (object F1). Additionally, `truth_metric_check.py` uses isotropic EDT on anisotropic vesicles, unmasked outer cube faces on placenta, and non-1-to-1 component F1.
- **Truth-peeked placenta threshold baked into shipped judge:** `techniques.py:208` / `checks.py:176` (`>= 1/3`) originated from picking `>= 3` with `WL011` GT in view (`findings-audit.md:58-72`).
- **Lamella holdout is neither blind nor balanced:** exposed pre-split AND on the live Explorer (`fibsem.py`, `samples.py`, `learn.py` hardcoding `img_0001, 0015, 0030, 0120`), inflated dev via `c03` surgery (`55.6% → 60.6%`), and **all 9 16-bit holdout images come from a single cluster (`c12`, 24.3% of holdout)**, while `dev_folds` 16-bit counts are `[9, 6, 2, 1, 1]`. 172 logged experiments on 42 clusters create adaptive overfitting risk; `shared/bench/run.py:89` still prints naive i.i.d. SE (±4.3% vs true cluster CI ±16 pts).
- **In-sample leakage in shipped ONNX weights:** `lam_l_s0.onnx` was trained on all 132 dev proofread masks (the exact folder opened by `readers.py:lamella_set`); `ves_loop` and `pla_loop` are in-sample on 28/47 and 11/20 volumes.
- **Strategic warning on `workspaces/will/judge100/`:** `pick_mask` (mask ONLY, zero image) already reaches 34.8% / 33.3% (vs 25% luck), showing the supervised CNN learns human proofreading style rather than image-mask fit. On 42 sequences with fixed `model_1..3`, a 4-way softmax CNN risks overfitting those 3 models and contradicting both the "no ground truth" brief and the team's "no black box" ledger decision.
- **Zero real human validation:** all review-order and A/B experiments (`EVAL.md`, `EVAL-2.md`, `lab-learns`) used simulated Claude/flip agents. Even a 15-minute blind check by 2–3 teammates on 20 lamella cases would strengthen Deliverable 4.

### 3. Literature & presentation gaps
- **Missing anchor citations for write-up:** Maier-Hein et al. 2024 (*Nature Methods*, **Metrics Reloaded** — directly explains our Dice vs surface-Dice vs object-F1 divergence); Isensee et al. 2021/2024 (**nnU-Net** — real-world source of correlated multi-mask ensembles); **Jungo et al. 2020** & **Mehrtash et al. 2020** (calibration shift & Dice-loss overconfidence); **DeVries & Taylor 2018**; **Fournel et al. 2021** (*MedIA*); **Roy et al. 2019**; **Hann et al. 2021**; **STEPS (Cardoso et al. 2013)** / **Spatial STAPLE (Akhondi-Asl & Warfield 2013)**; and bioimage standards (**OME-Zarr**, **BioImage.IO**, **FlyWire/CAVE**).
- **Verify abstract-only citations** in `docs/notes/2026-12-15-targeted-literature.md` sections 5–6 before quoting exact claims (note: `arXiv:2611.30582`, `2612.10489`, and `2609.10495` were confirmed real preprints on 16 Dec, but only their abstracts were read by Haiku).
- **Valency MCP prize ($750/$500/$250):** underused (only Zenk 2025 recorded). Using Valency to ground the missing bioimage/QC citations above strengthens both the write-up and prize eligibility.
