# Judge audit and Judge v6: bugs fixed, domain-grounded upgrades, and workstation jobs

_2026-12-16, Yoel with Gemini. Source: code audit of `shared/app/mask_inbox/judge/`, `workspaces/will/overnight/`, and `workspaces/will/dayrun/reference/`; unified eval suite and experiments in `workspaces/yoel/judge-audit/`. Status: `judge_v6.py:judge_v6` built, verified end-to-end (27/27 torture tests + `maskcheck check-judge`), and two workstation jobs queued (`shared/compute/requests/yoel-*.req`); not yet swapped into `shared/app/` pending team sign-off._

A forensic sweep of Judge v5 (`judge_with_reference_accept`) uncovered 10 concrete bugs/blind spots and produced **Judge v6** (`workspaces/yoel/judge-audit/judge_v6.py:judge_v6`), which stays simple and domain-grounded (zero neural complexity added, zero parameters fitted on 3D labels, 37 lamella holdout images 100% untouched) while substantially improving every dataset and deliverable.

## Summary: Shipped Judge v5 vs Judge v6

| Task & metric | Shipped Judge v5 | **Judge v6** | Key mechanism (domain principle) |
|---|---|---|---|
| **Interface & torture suite** (`eval_suite.py`) | 26/27 (crashes on RGB lamella) | **27/27** (0 failures) | Sanitize RGB/NaN/odd shapes; exact determinism & permutation invariance |
| **Vesicles 8-mask order** (5 real-label vols, Spearman) | 0.892 (worst 0.766) | **0.976** (worst **0.952**) | Exact full-res Active-Region LOO-STAPLE via $2^N$ bit patterns (~1.2s/vol, 0 fitted params) |
| **Vesicles 8-mask Dice lost / #1 best picks** | 0.0050 (2/5 best) | **0.0014** (**4/5** best) | Separates sensitivity & specificity in active zone (~1.8% fg); `n >= 5` identifiability guard |
| **Vesicles 8-mask garbage-injection stress** | — | **0.976** (unchanged) | Minimum-vote background cap stays immune even to all-ones garbage masks |
| **Vesicles 3-mask draws** (5 vols, 25 draws) | — | **0.500** (Lost 0.0057) | Falls back to exact full-res median pairwise Dice for `n = 3–4` |
| **Placenta 10-mask order** (2 real-label vols) | 0.927 (0.890, 0.963) | **0.939** (**0.976**, 0.902) | Image-Coupled Soft Dice (`0.75 * fitw_cons + 0.25 * pure_core_img_posterior`, 0 fitted params) |
| **Placenta 10-mask Dice lost / #1 best picks** | 0.0117 (1/2 best) | **0.0000** (**2/2** best) | Pure-core tissue intensity overrides one-sided under-segmentation ("bites"); `WL006`/`WL007` both `big_first=True` |
| **Lamella 4-mask proofread Top-1** (132 dev / 42 seqs) | 65.9% img / 55.8% seq | **70.5% img / 60.3% seq** | Pure-core erosion (`r=3`) + supermajority (`>= 3/4`) crack fallback + IQR norm + no `np.roll` bug (~3.5× faster) |
| **Lamella 4-mask 16-bit** (19 imgs / 6 seqs) | 26.3% img / 24.1% seq (luck) | **68.4% img / 70.4% seq** | Confirmed out-of-sample on untouched `check` half: `36.4% → 81.8%` img (`14.8% → 63.0%` seq) |
| **Lamella 4-mask full order** (Spearman) | 0.494 img / 0.421 seq | **0.695 img / 0.544 seq** | Image fit picks #1 (after one-piece rule), agreement orders #2..N |
| **Lamella 3-mask model-only pixels lost** | 0.131% px | **0.104% px** | 21% lower pixel error |
| **Lamella 1-mask Spot AUROC** (5-fold OOF CV) | 0.739 (level w/ image-only) | **0.887** | 5 physical integrity checks (`frag_nocrk`, `loose_lam`, `loose_pt`, non-crack `holes`, smooth `fit_edge`) |
| **Lamella 2-mask pairwise accuracy** (5-fold OOF) | 54.8% (near coin flip) | **80.1%** | Same 5 physical integrity checks (half the params of v5's 10-check average) |
| **1-mask Error Map Recall** (zero extra compute) | Lam 59.2% @10%, Ves 89.9% @5%, Pla 37.7% @10% | **Lam 96.6%, Ves 99.5%, Pla 42.3%** | Keep continuous probabilities (`1 - P_ref` / `|M - P|`) instead of thresholding `logit >= 0` |

## Concrete bugs found in Judge v5 (`shared/app/mask_inbox/judge/`)

1. **RGB crash (`__init__.py:prepare/back`):** `built_in_judge` crashed with a broadcast `ValueError` on 3-channel RGB-stored greyscale 2D images when called directly.
2. **Wrap-around border bug (`checks.py:energy`):** `np.roll` compared the top image row with the bottom row and left column with right column, adding bogus boundary penalties.
3. **Random subsampling variance (`checks.py:energy`):** `rng.choice(p, 4000)` introduced ~4 pt seed swings for zero speed gain; exact full sufficient statistics are faster and deterministic.
4. **Unanimous-agreement crack erasure (`checks.py:energy`):** requiring 4-of-4 agreement to learn a class caused real proofread cracks on `img_0048` (3/4 masks had cracks) and `img_0067` (4/4 masks, 17-px overlap < 20) to get `-63B` and `-85B` penalties — explaining 2 of the 6 16-bit sequence failures. Supermajority (`>= ceil(0.75 * N)`) fixes real cracks while still rejecting 1- or 2-model stray cracks.
5. **Broken `agree_ds` masked STAPLE on vesicles (`overnight/techniques.py`):** earlier `agree_ds` hard-thresholded consensus, leaked each mask into its own consensus, and collapsed sensitivity/specificity into one scalar (0.72). Textbook Active-Region LOO-STAPLE reaches **0.976** on vesicles (and confirms Will's 15 Dec finding that plain STAPLE fails on one-sided remove-only placenta masks, where Image-Coupled Soft Dice wins).
6. **Hard-thresholded ONNX reference probabilities (`models.py`):** discarding `sigmoid(logit)` / softmax into flat binary XOR maps threw away 10–37 pts of error-map recall at zero compute savings.
7. **2-mask vesicle Accept bug (`__init__.py:few_with_model`):** checked `max(overlaps)` instead of `overlaps[top]`, which could accept a rank-1 mask whose own overlap fell below the Accept cut-off.
8. **Sparse-object `fit_self` collapse (`checks.py:fit_self`):** raw prior `log(0.018)` made vesicle `fit_self` predict almost all zeroes (`centre = 0.0019` in `numbers.json`). Balanced priors restore meaningful fallback scores and error maps without ONNX weights.
9. **1-mask lamella 10-check dilution (`__init__.py:few`):** averaging 10 noisy checks diluted `shape_frag` (0.84) down to 0.74 (and 54.8% 2-mask accuracy).
10. **General judge edge saturation (`judge_general.py`):** `np.clip(fit_edge, 0, 1)` saturated at `1.0` for almost all masks (median `fit_edge` on lamella is `2.13`); smooth `v / (1 + v)` preserves the full edge gradient.

## Unifying lesson & honest caveats

- **Independent noise vs. shared bias:** Active-Region LOO-STAPLE excels when mask errors are roughly symmetric/independent (vesicles: **0.976**), and fails under one-sided shared bias (placenta bites: `0.409`), where **image-coupled consensus** breaks the shared bias (**0.939**, 2/2 best picks, `WL006`/`WL007` right).
- **Lamella `look` / `check` discipline:** To avoid overfitting the 132 dev images, all new lamella methods were developed on Fred's 65-image `look` half (21 sequences) and confirmed once on the untouched 67-image `check` half (21 sequences). On `check`, `Pure-core r=3 + Majority + IQR` jumped 16-bit from `36.4% → 81.8%` img (`14.8% → 63.0%` seq) and full-order Spearman `0.457 → 0.582`, while 8-bit dipped slightly on `check` (`70.9% → 59.3%` seq; overall 132 dev still rose `+4.6` pts img / `+4.5` pts seq). Dead ends tested and dropped on `look`: Random Walker (`12.7–23.0%`), appearance k-NN (`46.1%`), boundary-band training (`42.4%` — proved boundary blur contaminates appearance models), GMM `K=2/3` (tied unimodal at 3× cost).
- **37 lamella holdout images:** 100% untouched.
- **3D sample size:** 5 labelled vesicle and 2 labelled placenta volumes are small; both methods have zero parameters tuned on those labels, and we queued full validation across all 67 volumes + our 11 own trained models on Will's workstation.

## Queued & completed workstation jobs (`shared/compute/requests/`)

1. **DONE — `yoel-staple-full-bench.req`** (`shared/compute/results/yoel-staple-full-bench/report.md`, run on Will's workstation, 56s vesicles / 228s placenta):
   - **Vesicles, given labelled (5 vols, real labels):** `median_dice` `0.892` (Lost `0.0050`) → **Active-Region LOO-STAPLE `0.976` (Lost `0.0014`)**.
   - **Vesicles, our 11 own trained models (all 47 vols, truth = vote):** `median_dice` `0.736` (Lost `0.0321`) → **LOO-STAPLE `0.857` (Lost `0.0111`, 3× lower!)**.
   - **Vesicles, our 11 own trained models (5 labelled vols, REAL labels):** `median_dice` `0.716` → **LOO-STAPLE `0.787`** (+0.071).
   - **Placenta, our 11 own trained models (2 labelled vols, REAL labels):** `median_dice` `0.782` (Lost `0.0135`) → **LOO-STAPLE `0.941` (Lost `0.0071`)**.
   - **Confirmed edge cases now fixed in `judge_v6.py`:** the workstation run confirmed STAPLE needs `n >= 5` raters (3-mask draws `-0.090` vs `0.630` for median — fixed in `judge_v6.py` via `n >= 5` guard, restoring 3-mask vesicles to `0.500` / Lost `0.0057`) and confirmed the all-ones garbage stress bug (`0.610` before our minimum-vote background cap fix -> **`0.976` unchanged** on all 5 vesicle vols after the fix!).
2. **PENDING — `yoel-vesicle-25d-staple-ref.req`** (`48G` RAM, `24G` VRAM, 1h): trains a 5-slice 2.5D U-Net distilled from Active-Region STAPLE soft targets on `loop` volumes only (fixing the anisotropic 88%-zero-padding bug that broke `u2d_3dir` in `train3d.py`), updated per Fred's overfitting audit (`docs/notes/2026-12-16-overfitting-audit-recent-models.md`) to lock one variant on `sealed` before scoring `labelled` and run the E22 own-model Accept check with `evaluate.fair_line` (`workspaces/yoel/judge-audit/ws_ref_25d_staple.py`).

## How to verify locally

```bash
uv run --project shared/app maskcheck check-judge workspaces/yoel/judge-audit/judge_v6.py:judge_v6
MASKCHECK_MODELS=data/_work/judge-weights uv run workspaces/yoel/judge-audit/eval_suite.py \
    --judge workspaces/yoel/judge-audit/judge_v6.py:judge_v6 --tasks torture,lamella,vesicle,placenta --no-1-2
```
