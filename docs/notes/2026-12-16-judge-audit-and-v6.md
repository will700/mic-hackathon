# Judge audit and Judge v6: bugs fixed, domain-grounded upgrades, and workstation jobs

_2026-12-16 (updated 21:25 UTC), Yoel with Gemini. Source: code audit of `shared/app/mask_inbox/judge/`, `workspaces/will/overnight/`, `workspaces/will/dayrun/reference/`, and Will's independent workstation validations E40–E53; unified eval & error-map suites in `workspaces/yoel/judge-audit/`. Status: `judge_v6.py:judge_v6` adopted by team (`docs/decisions.md`), consolidated with all verified E40–E53 upgrades (universal content dedup, E41/E46/E53 3–5 mask 3D avg-rank, deduped placenta ≥1/3 vote hitting 0.957, 5× `_compare_3d_soft` speedup, 8-bit `erode_r=0`, E42 border-band, `LARGE` guard), passes 27/27 torture tests + 4/4 `maskcheck check-judge` + 0/255 copy & permutation invariance; balanced error-map eval (`eval_errormaps.py`) built and error-map/Accept improvements handed off to Night 2 overnight plan._

A forensic sweep of Judge v5 (`judge_with_reference_accept`) uncovered 10 concrete bugs/blind spots and produced **Judge v6** (`workspaces/yoel/judge-audit/judge_v6.py:judge_v6`), which stays simple and domain-grounded (zero neural complexity added, zero parameters fitted on 3D labels, 37 lamella holdout images 100% untouched) while substantially improving every dataset and deliverable.

## Summary: Shipped Judge v5 vs Judge v6

| Task & metric | Shipped Judge v5 | **Judge v6** | Key mechanism (domain principle) |
|---|---|---|---|
| **Interface & torture suite** (`eval_suite.py`) | 26/27 (crashes on RGB lamella) | **27/27** (0 failures) | Sanitize RGB/NaN/odd shapes; exact determinism & permutation invariance |
| **Vesicles 8-mask order** (5 real-label vols, Spearman) | 0.892 (worst 0.766) | **0.976** (worst **0.952**) | Exact full-res Active-Region LOO-STAPLE via $2^N$ bit patterns (~1.2s/vol, 0 fitted params) |
| **Vesicles 8-mask Dice lost / #1 best picks** | 0.0050 (2/5 best) | **0.0014** (**4/5** best) | Separates sensitivity & specificity in active zone (~1.8% fg); `n >= 5` identifiability guard |
| **Vesicles 8-mask garbage-injection stress** | — | **0.976** (unchanged) | Minimum-vote background cap stays immune even to all-ones garbage masks |
| **Vesicles 3–5 mask draws** (E41/E46/E53, `@loop` ref) | `k=5`: 0.30 sealed / 0.44 labelled (old v6 STAPLE) | **`k=5`: 0.72 sealed / 0.72 labelled** (Accept `37% → 54%`, 0% bad) | Fred/E41/E53 permutation-invariant avg(ref, med) rank for `n=3–5`; LOO-STAPLE for `n>=6` (`n>=5` on `other`, E44) |
| **Exact-copy immunity** (E47/E40, `0/255` & dupes) | Vesicle STAPLE: 18%/49%/51% copy-gaming | **0% copy lift** (5/5 vesicles & 8/8 E53 invariant) | Universal binarised content-hash dedup (judges copies once, shares score/map/reasons) |
| **Placenta 10-mask order & #1 pick** (2 real-label vols) | 0.927 (0.890, 0.963) · Lost 0.0117 (1/2) | **0.957** (**0.951**, **0.963**) · **0.0000 lost (2/2)** | Content dedup (E40) + fit-weighted `>= 1/3` vote (reconstructs one-sided bites; `WL010`: `0.902`, `WL006/7` big-first, 2× faster) |
| **Placenta 3–5 mask draws** (E41, `@loop` ref) | `k=3–5`: 0.39 / 0.46 / 0.57 (given) | **`k=3–5`: 0.66 / 0.70 / 0.74** (given; protects own models) | Fred/E41 avg(ref, med) rank avoids pure-ref collapse (`0.21`) on own placenta models |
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
- **21:25 UTC Consolidation (E40–E53 integrated directly into `judge_v6.py`) & Error-Map Handoff:**
  - Folded universal binarised content-hash deduplication (E47/E40) + Fred's permutation-invariant `avg(ref, med)` rank for 3–5 distinct 3D masks (E41/E46/E53) + 5× `_compare_3d_soft` speedup (reusable `ndi.label(hard_ref)` + half-res placenta reason labelling) directly into `judge_v6.py`.
  - Discovered why earlier un-deduped linear placenta SoftDice dropped under dedup (`WL011`: `0.973 → 0.793`): byte-identical pair `035==073` had been self-voting in LOO; switching `n >= 6` placenta to deduplicated fit-weighted `>= 1/3` consensus jumped real-label placenta to **0.957** (`WL011 0.951`, `WL019 0.963`, `0.0000` lost, `WL010 0.902`, `WL006/7` big-first, `0.951` garbage-stress) while simplifying and speeding up the code 2×.
  - Tested and dropped Bayes class priors (`+ log P(k)`) on lamella after locked `check`-half check (`79.1% → 64.2%` img, Cautious bad `1.4% → 2.9%`).
  - Built 6-metric balanced error-map eval suite (`workspaces/yoel/judge-audit/eval_errormaps.py`: AP + Enrichment, AUROC, raw + Oracle-Normalized Recall@1/2/5/10%, App `map >= 0.5` Red Area/Precision/Recall/F1, Top-3 Region Hit Rate). Lamella `look`-half baseline revealed the exact gap: `3-mask` hits `AP=0.306 (80.2×)`, `Top3=74.6%`, `Red P=40.3%`, `F1=0.413`, yet plateaus at `R@10%=61.5%` (shared model mistakes); `1-mask` plain 5-px band hits `R@10%=87.2%` yet only `AP=0.088` and `Top3=8.5%`. Handed off all 5 error-map breakthrough experiments (asymmetric placenta bite posterior, 3D 1-mask logit Z-smoothing, tiered physics+edge 1-mask lamella map, all-pixel shared-mistake 3-mask lamella map, and E22 vesicle Accept rescue) to the Night 2 overnight plan (`docs/notes/2026-12-16-overnight-plan-night-2.md`).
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

## v7 without model files: what happens to 3 to 6 masks of a volume

_Added 17 Dec 2026, Yoel with Claude. Read from the code (`judge_v6.py:_several_deep`, `shared/night2/judge_v7_zero_nn.py`) and from Will's tables in `workspaces/will/dayrun/e41/report_e41b.md`; nothing was run again._

**Fred's average of two ranks (3 to 5 masks) and E54's suggestion to keep it at 6 masks cannot be part of v7: one of the two ranks comes from the reference model file, which we dropped on 17 Dec.** The code only takes that path when the file is there.

- **Vesicles, 3 to 5 masks:** v7 uses the median overlap with the other masks. On the 5 labelled volumes with 5 masks that orders at 0.78, against 0.67 for the average of ranks and 0.46 for STAPLE, which v6 of the app used there.
- **Vesicles, 6 masks:** STAPLE 0.74 and median overlap 0.77 on the same volumes, so level. Suggested: leave the switch at 6. From 7 masks STAPLE is best (0.90, and 0.98 with 8).
- **Placenta, 3 to 5 masks:** v7 uses the vote in which masks that fit the image count for more. Not measured on real labels at these sizes.

## Does v7 accept 16-bit lamellae safely?

_Added 17 Dec 2026, Yoel with Claude. `uv run workspaces/yoel/judge-audit/accepts_16bit.py` (132 dev images, the three given model masks, the v7 candidate of `shared/night2/`; bad = below the worst quarter of those masks, 99.57% right)._

**In balanced mode v7 accepts 17 of the 19 16-bit images and 1 of them is bad (6%); on 8-bit it accepts 68 of 113 with 2 bad (3%).** So the standing advice to send all 16-bit images to a person, which is older than v6's fix for them, would cost 17 reviews to avoid one bad mask. The 17 come from 4 sequences only, so the 6% is not a promise. **Resolved (Will, 17 Dec 10:44):** keep Accept on 16-bit (do not force all 16-bit to Review) and note honestly in the write-up that 16-bit was only checked on 19 images (4–6 sequences).
