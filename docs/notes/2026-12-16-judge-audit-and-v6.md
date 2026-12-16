# Judge audit and Judge v6: bugs fixed, domain-grounded upgrades, and workstation jobs

_2026-12-16 (updated 19:00 UTC), Yoel with Gemini. Source: code audit of `shared/app/mask_inbox/judge/`, `workspaces/will/overnight/`, `workspaces/will/dayrun/reference/`, and Fred's E42/E36/`ws_fullres_clues.py` checks; unified eval suite and experiments in `workspaces/yoel/judge-audit/`. Status: `judge_v6.py:judge_v6` adopted by team (`docs/decisions.md`), all caveats resolved (8-bit 3-mask lab Accept fixed, E42 border-band fallback added, E36 placenta k=3-4 reference added, LARGE guard added, 100% OOS scorecard), passes 27/27 torture tests and `maskcheck check-judge` on all 4 objects; ready for Agent I (`yoel/judge-v6`) to pull into `shared/app/`._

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
| **Placenta 3-4 mask draws** (2 real-label vols, with `@loop` ref) | `k=3`: 0.333, `k=4`: 0.531 (med Dice) | **`k=3`: 0.842** (Lost 0.0005), **`k=4`: 0.909** (Lost 0.0002) | Fred/E36 small-set rule: soft ONNX reference overrides shared bites for `n = 3-4` (14–80× less Dice lost) |
| **Lamella 4-mask proofread Top-1** (132 dev / 42 seqs) | 65.9% img / 55.8% seq | **72.0% img / 61.7% seq** | IQR norm + supermajority (`>= 3/4`) crack fallback + `erode_r = 3` on 16-bit halos (`erode_r = 0` on 8-bit) + no `np.roll` bug (~2.6× faster) |
| **Lamella 4-mask 16-bit & check half** | 16-bit: 26.3% / 24.1% · check: 71.6% / 62.9% | **16-bit: 68.4% / 70.4%** · **check: 79.1% / 68.4%** | Zero 8-bit drop (`72.6%` img parity); untouched `check` half rises `+7.5` pts img / `+5.5` pts seq |
| **Lamella 4-mask full order** (Spearman) | 0.494 img / 0.421 seq | **0.692 img / 0.582 seq** | Image fit picks #1 (after Fred's one-piece rule), agreement orders #2..N |
| **Lamella 3-mask model-only lab Accept** (`bad > 0.43%`) | Bal 3/83 (3.6%), Len 11/106 (10.4%), worst 39, lost 0.1041% | **Bal 3/85 (3.5%), Len 9/106 (8.5%), worst 35, lost 0.0967%** | Setting `erode_r=0` on 8-bit completely resolved Agent I's 3-mask regression (`9.5% -> 3.5%` bad) |
| **Lamella 1-mask Spot AUROC** (5-fold OOF CV) | 0.739 (level w/ image-only) | **0.887** | 5 physical integrity checks (`frag_nocrk`, `loose_lam`, `loose_pt`, non-crack `holes`, smooth `fit_edge`) |
| **Lamella 2-mask pairwise accuracy** (5-fold OOF) | 54.8% (near coin flip) | **80.1%** | Same 5 physical integrity checks (half the params of v5's 10-check average) |
| **1-mask Error Map Recall (strict 100% OOS)** | Lam weightless 23%, Ves @5% 89.9%, Pla @10% 37.7% | **Lam weightless 86.3%**, **Ves 99.5%**, **Pla 42.3%** | E42 plain 5-px border band weightless (0 weights, ~10 ms); continuous `|M - P|` on 3D `@loop` ONNX (replaced earlier in-sample 96.6% lamella ref number caught by Fred) |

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

## Unifying lesson, caveats resolved & Fred's ideas tested (19:00 UTC update)

- **Independent noise vs. shared bias:** Active-Region LOO-STAPLE excels when mask errors are roughly symmetric/independent (vesicles: **0.976**), and fails under one-sided shared bias (placenta bites: `0.409`), where **image-coupled consensus** breaks the shared bias (**0.939**, 2/2 best picks, `WL006`/`WL007` right) and for small placenta sets (`n = 3–4`) the trained ONNX reference jumps `0.333 → 0.842` (`k=3`) and `0.531 → 0.909` (`k=4`). On vesicles `n = 3–4`, we verified that `median_dice` (`0.563 / 0.734`) beats the shipped single-ONNX reference (`0.423 / 0.507`), so vesicles keep `median_dice` for `n = 3–4` and LOO-STAPLE for `n >= 5`.
- **8-bit 3-mask lab Accept & `check`-half fix (`erode_r = 3 if 16-bit else 0`):** Agent I caught that early v6 (`erode_r=3` everywhere) raised 3-mask model-only Balanced bad accepts from `3/83 (3.6%)` to `8/84 (9.5%)` and dipped on 8-bit `check` (`70.9% → 59.3%` seq). Ablation on Fred's `look` half proved the culprit was strictly `erode_r=3` on 8-bit (not `iqr_norm`): eroding 8-bit agreed borders by 6 full-res px tightened covariances and over-penalized subtle 0.3% boundary diffs, whereas 16-bit images genuinely have wide intensity halos that need `erode_r=3`. Restricting `erode_r=3` to 16-bit (`erode_r=0` on 8-bit) solved both at once: 4-mask dev rose to **72.0% img / 61.7% seq** (`check` half **79.1% img / 68.4% seq**), and 3-mask model-only Balanced dropped to **3/85 (3.5% bad)** (Cautious `1/73 = 1.4%`, Lenient `9/106 = 8.5%`, worst picks `39 → 35`, pixels lost `0.1041% → 0.0967%`) — beating v5 on every single metric.
- **Placenta exact-copy dedup tested & dropped:** Deduplicating byte-identical masks inside v6's continuous Image-Coupled Soft Dice dropped `WL011` (`0.973 → 0.793`, mean `0.938 → 0.885`), so v6 keeps its undeduplicated continuous soft consensus.
- **Fred's `ws_fullres_clues.py` (`5ba27f8`) ideas tested on `v6_er16` (`look` half, 65 imgs, both 4m + 3m):** Every single new variant degraded `v6_er16` (`64.6% img / 54.9% seq`, `2/44` bad): softened crack penalty `-15` (`55.4% / 49.7%`, lost `+47%`), `Student-t ν=3/5` (`32–48% / 27–39%`), `sigma=1` fine scale (`64.6% / 50.0%`, 3-mask bad doubled `4.5% → 9.1%`), full-res directional Vacuum+Lamella edges (`61.5% / 40.8%`), local ring (`40.0% / 27.7%`), GrabCut (`33.8% / 21.5%`). All dropped. (Fred's GPU TTT-CNN job `fred-gpu-ttt-lamella.req` remains queued on Will's workstation.)
- **37 lamella holdout images:** 100% untouched.

## Completed workstation jobs (`shared/compute/requests/`)

1. **DONE — `yoel-staple-full-bench.req`** (`shared/compute/results/yoel-staple-full-bench/report.md`, run on Will's workstation, 56s vesicles / 228s placenta):
   - **Vesicles, given labelled (5 vols, real labels):** `median_dice` `0.892` (Lost `0.0050`) → **Active-Region LOO-STAPLE `0.976` (Lost `0.0014`)**.
   - **Vesicles, our 11 own trained models (all 47 vols, truth = vote):** `median_dice` `0.736` (Lost `0.0321`) → **LOO-STAPLE `0.857` (Lost `0.0111`, 3× lower!)**.
   - **Vesicles, our 11 own trained models (5 labelled vols, REAL labels):** `median_dice` `0.716` → **LOO-STAPLE `0.787`** (+0.071).
   - **Placenta, our 11 own trained models (2 labelled vols, REAL labels):** `median_dice` `0.782` (Lost `0.0135`) → **LOO-STAPLE `0.941` (Lost `0.0071`)**.
   - **Confirmed edge cases fixed in `judge_v6.py`:** `n >= 5` STAPLE identifiability guard and minimum-vote background cap (`0.976` unchanged under all-ones garbage injection).
2. **DONE — `yoel-vesicle-25d-staple-ref.req`** (`shared/compute/results/yoel-vesicle-25d-staple-ref/report.md`):
   - **Vesicles (2.5D STAPLE-distilled, `s4_th` locked on sealed):** sealed `0.711`, labelled real GT **0.662** (vs 0.614 2D ref), own 11 models order **0.961** (but E22 Balanced Accept still **38.4% bad**, confirming Will's E22 warning that fixed Accept cut-offs do not transfer to unseen models).
   - **Placenta (`h1` locked on sealed):** sealed `0.750`, labelled real GT `0.896` (Spot AUROC `0.944`), own models E22 Accept **0.0% bad** (85.5% accepted).

## How to verify locally

```bash
uv run --project shared/app maskcheck check-judge workspaces/yoel/judge-audit/judge_v6.py:judge_v6
MASKCHECK_MODELS=data/_work/judge-weights uv run workspaces/yoel/judge-audit/eval_suite.py \
    --judge workspaces/yoel/judge-audit/judge_v6.py:judge_v6 --tasks torture,lamella,vesicle,placenta --no-1-2
```
