# Overnight Plan (Night 2, 16 to 17 Dec): 100% Zero-NN Shipped Judge + Closed-Loop Retraining Proof

_2026-12-16, 21:55 UTC (finalized with Yoel's 100% Zero-NN Shipped Judge pivot + complete pre-built `shared/night2/` anti-sabotage suite), Yoel with Gemini. Source: full repo audit, `113ece8b` Judge v6 consolidation, `eval_errormaps.py`, published paper/SI audit (`PMC12296509`, `S-BIAD4303`, `AM_segmentation_manager`), and Reference-Model thread alignment. Status: **PRE-BUILT & READY TO LAUNCH** in `shared/night2/`; hard freeze **08:30 UK on 17 Dec**._

A rung-by-rung, sabotage-proof overnight execution plan across Will's GPU/CPU workstation (RTX PRO 6000 96 GB + 128 cores) and Yoel's CPU targeting a **100% Zero-Neural-Net Shipped Judge** (zero ONNX weights, zero GT anywhere in train or test, 100% interpretable microscopy physics + statistical consensus) **and** a **GPU-verified Closed-Loop Active Retraining Proof** showing our zero-NN QC tool measurably improves real downstream segmentation models — ahead of tomorrow's submission sprint (deadline **18 Dec, 05:00 UK**).

---

## FOR CLAUDE (OPUS) RUNNING NIGHT 2: STRICT ANTI-SABOTAGE OPERATOR CONTRACT

_Read this BEFORE running a single command. All primary Night 2 experiments are **pre-built and locked** inside `shared/night2/` with hard runtime assertions (`guards.py`) and cryptographic SHA-256 receipts (`audit_night2.py`). Your job is disciplined execution, monitoring, clean diagnostics, and honest reporting — NOT rewriting or shrinking the experiments._

### The 10 Non-Negotiable Commandments
1. **Run every pre-built `shared/night2/*.py` script VERBATIM.** **NEVER** shrink `base_channels`, `base_steps`, `ft_steps`, `seeds`, `folds`, `budgets`, `n_draws`, or drop any paired arm (`mc_diverse_patch`, `oracle`, etc.). **NEVER** report a `--smoke` run as a result.
2. **Log EVERY deviation in `shared/night2/deviations.md`.** If a pre-built script hits a genuine crash (missing package, path error, OOM), apply the smallest possible bug-fix, commit with `fix(night2): ...`, and append the exact traceback + diff to `shared/night2/deviations.md`. If 0 deviations occurred, write `"0 deviations from Gemini spec"`. Any silent edit trips `audit_night2.py` (SHA-256 mismatch).
3. **NEVER declare a scientific hypothesis "failed" on a broken training run.** Every script imports `shared/night2/guards.py` (`assert_no_holdout`, `assert_no_seq_leak`, `assert_no_labelled_3d`, `assert_training_healthy`, `stamp_result`). In Objective 4, if `oracle` fails to beat/match `random`, treat it as a **harness bug** (`SANITY_FAIL`), NOT a negative scientific finding.
4. **Strict paired comparability always.** Every comparative arm starts from the **exact same saved checkpoint**, uses the **exact same fine-tuning schedule**, and evaluates on the **exact same untouched validation split**.
5. **No metric cherry-picking.**
   - Every error-map claim MUST report all 6 `workspaces/yoel/judge-audit/eval_errormaps.py` metrics (`AP`, `AUROC`, `R@1/2/5/10%` + `OR5/10`, `Red>=0.5` Area/Prec/Rec/F1, `Top-3` hit rate, latency).
   - Every ranking / closed-loop claim MUST report **cluster-grouped means** (per milling sequence or per volume) with **95% cluster-bootstrap CIs** via `guards.cluster_bootstrap_ci`.
   - Every Accept claim MUST report **both coverage AND bad-among-accepted** (fair leave-one-out bad line).
6. **Zero leakage & zero banned downloads.** NEVER open the 37 locked lamella holdout images (`shared/splits/lamella_split.json`); NEVER tune on the 5+2 labelled 3D volumes or Fred's 67-image `check` half; NEVER download `zenodo.21804785`, `zenodo.15322367`, or `S-BIAD4303` masks.
7. **Target a 100% Zero-NN Shipped Judge.** Do NOT build neural networks intended for `shared/app/`! GPU compute goes FIRST to **Objective 4 (Closed-Loop Active Retraining)** and **Track 0.4 (`judge100` own-model overfitting audit)**. Neural-judge ablations (`Ref3D-Ens`, `BorderCritic`) are **Reserve-Only** (only if all primary tracks finish early, strictly as *"why we didn't ship a neural judge"* ablation evidence).
8. **Do NOT overwrite shipped/teammate files.** NEVER edit `shared/app/`, `workspaces/yoel/judge-audit/judge_v6.py` (`113ece8b`), `workspaces/will/overnight/`, `workspaces/fred/`, `workspaces/giorgia/`, or existing lines of `docs/decisions.md`. Write Night 2 outputs strictly under `shared/night2/` and caches under `data/_work/night2/`.
9. **Keep the RTX PRO 6000 GPU and 128-core CPU busy in parallel.** Launch jobs via `shared/overnight/launch` (hard memory/VRAM/time caps, `<= 4h` per job). Never end your turn while jobs are running (`WAIT=540 shared/overnight/launch --wait`). Run `uv run shared/night2/audit_night2.py` and push to `main` every rung (`<= 90 min`).
10. **Hard freeze at 08:30 UK (17 Dec).** Stop launching new experiments at 08:00 UK; spend 08:00–08:30 running `audit_night2.py`, assembling a clean zero-NN `judge_v7` candidate (ONLY green pre-registered winners!), verifying `maskcheck check-judge` (all 4 objects, zero weights!) + 27/27 torture, generating publication figures, and pushing the final Morning Report.

---

## Morning brief

_Overwritten by the Night 2 runner (headless Claude on Will's workstation) at each rung. Last: 17 Dec 03:50 UK. Live state: `shared/night2/STATE.md`._

- **Running:** `n2-cl-lam` (4A, ~12 min per fold×seed, 15 of them: may hit its 3 h cap; it caches per fold/seed, so a relaunch resumes), `n2-j100-audit` (0.4, running 30 min, estimate was 15), `n2-z3d` (Z1/Z2), `n2-em0` (EM-0 baseline). `n2-v6-own` is Yoel's request, started by Will's own chat, not by this runner; not started yet.
- **4A closed loop, lamella (`n2-cl-lam`, done 02:06; audit FAIL: the run's own sanity flag `oracle_beats_or_matches_random=False`).** 5 folds × 3 seeds, all 15 base models healthy. Wrong pixels on held-out sequences (mean per sequence; base model 5.52%). **K = 10 images corrected:** random 4.32%, judge-worst one mask (`mc_worst_1m`) 3.55%, worst + diverse scenes (`mc_diverse_1m`) 3.38%, oracle 3.69%. Against random: `mc_diverse_1m` −0.93 pp (95% sequence CI −0.45 to −1.56), `mc_worst_1m` −0.77 pp (−0.18 to −1.52): **gate (CI clear of 0) met at K = 10 for these two arms.** **K = 3 and 5: no label-free arm is clear of random** (best `mc_diverse_1m` K=5: −0.26 pp, CI +0.08 to −0.64). `mc_diverse_patch` (fix only the top-3 blobs) is no better than random and worse at K = 5 (+0.27 pp, CI +0.01 to +0.52); arrival order is worse at K = 5. **The sanity flag:** at K = 5 the oracle (images with the truly worst error) is 0.24 pp *worse* than random (CI −0.12 to +0.61), so by the contract this run is a harness `SANITY_FAIL`, not a clean result. My reading: training on the truly worst images is not an upper bound on what helps training (with 3 or 5 images the worst ones may be odd scenes), and the fine-tunes are noisy at this size; at K = 10 the oracle does beat random (−0.63 pp, CI −0.11 to −1.29). 12 comparisons were made (4 label-free arms × 3 K); two clear 0, both at K = 10. **Diagnosis (from the cached rows, 02:30):** three random draws at the same K differ from each other by about 0.55–0.6 pp (s.d.), larger than any arm's mean edge at K = 3 or 5 (0.1–0.4 pp), so those budgets are under-powered rather than evidence either way; the oracle beats random in 8/15, 7/15 and 10/15 fold×seed runs at K = 3, 5, 10, judge-worst in 9, 10 and 12, worst + diverse in 9, 9 and 11, and arrival order in 0/15 at K = 5 (consecutive images of one scene). Report `shared/night2/out_closed_loop_lamella.md`; figure `shared/night2/figures/closed_loop_lamella.png`.
- **4B closed loop, SynapseNet (done, audit PASS):** fine-tuning on the 3 or 5 stream tomograms where 3 base models agree least (label-free) lifts sealed real-GT Dice from 0.63 to 0.743 (K=3) and 0.760 (K=5); random picks give 0.651 and 0.668. Difference vs random +0.092 (95% CI over volumes −0.014 to +0.203) and +0.092 (−0.000 to +0.187). **Gate (CI > 0): missed, just.** The agreement pick equals the oracle (true-worst) pick. The whole gain is 3 of 18 sealed volumes (`syn_tr000/001/004`) where the base model fails (Dice 0.04 → 0.74); on the other 15 it is level with random (0.744 vs 0.759 at K=3, 0.764 vs 0.764 at K=5). Plain reading: the score finds the tomograms the model cannot do at all, and training on those fixes that kind; it does not help where the model already works. The score is mean pairwise Dice of 3 models, not judge v6. Report `shared/night2/out_closed_loop_synapsenet.md`.
- **Z1/Z2, 3D weightless (`n2-z3d`, done 23:53, audit PASS): every gate missed on real labels.** Z1 placenta 3–5 masks: screening on the unlabelled volumes (truth = vote of left-out masks) chose `avg_rank_gmm_fitw` (0.77/0.84/0.90 for k=3/4/5, plain median Dice 0.70/0.55/0.72), but on the 2 labelled volumes it scored 0.05/0.61/0.67 against plain median Dice 0.47/0.70/0.67: worse, gate (labelled ≥ 0.80) missed. Z2a placenta 1–2 masks: `fit_self` stays the pick (unlabelled 0.86, labelled Spearman 0.29, pair 60%); gate (≥ 0.80) missed. Z2b vesicles 1–2 masks, the six Glynn-paper physics checks: on the 5 labelled volumes no single check passes Spearman 0.31; the composite reaches 0.24 (pair 60%) against the gate's 0.50. Weightless vesicle 1-mask error map: AP 0.10, Top-3 32%. Lesson: the left-out-mask vote on unlabelled volumes picked a method that real labels reject; only 2 labelled placenta and 5 vesicle volumes, so all of this is thin either way. Report `shared/night2/out_zero_nn_3d.md`.
- **EM-0 baseline (`n2-em0b`, done 00:07):** lamella `look` 3-mask AP 0.306, R@10% 61.5%, Top-3 74.6%; 1-mask AP 0.088, Top-3 8.5% (same as the plan's numbers). `shared/night2/out_em0_baseline.md`.
- **Error maps (`n2-em-zero`, done 00:08, audit PASS). Two of three gates passed.** **EM-3, lamella 1 mask, PASS:** on the locked `check` half, AP 0.077 → 0.154, Top-3 9.5% → 47.1%, R@10% 85.4% → 94.8%. Caveat: its red area (≥ 0.5) shrinks to 0.2% of pixels and catches 7% of the wrong ones (was 84%), so it is good for ranking places, not as a red overlay as it stands. **EM-4, lamella 3 masks, PASS (small):** `check` R@10% 61.1% → 70.3%, AP 0.318 → 0.325, red precision 40.1% → 38.5% (no collapse), Top-3 74.9% → 73.8%. **EM-1, placenta bite-aware, gate MISSED:** on the 2 labelled volumes AP 0.79 → 0.94, Top-3 95% → 100%, but R@10% 45.7% → 52.9% against the gate's 65%. Its perfect score on the unlabelled volumes (AP 1.000) is circular: there the truth is itself a vote of masks. `shared/night2/out_error_maps_zero_nn.md`.
- **Objective 5 (`n2-prio-gen`, done 00:10, audit PASS).** **5C skewness guard, PASS:** `judge_general` as `--object other` goes from Spearman 0.445 to 0.957 on the 2 labelled placenta volumes (the guard fired on both) and stays 0.976 on the 5 labelled vesicle volumes (fired on none). Caveat: 7 volumes in all, and the rule it switches to is the one v6 already uses for placenta at n ≥ 6. **5A diverse Z-slices, mixed:** spacing the K worst slices ≥ 3 apart hits more distinct 3D error blobs (vesicles K=5: 18.6% vs 13.2% for naive top-K; placenta 6.7% vs 5.3%) but slightly fewer error pixels (vesicles 2.09× uniform vs naive 2.32×). Both beat uniform slices. **5B review order (simulated expert, lamella 3 masks, 38 Review images):** with a perfect expert, `evi_per_sec` fixes most in the first 60 s (+52k px vs `sure_then_big` +49k, `biggest` +31k); with 10% or 20% expert error `sure_then_big` fixes most in the first 60 s (+42k / +30k vs +32k / −2k). No pre-registered gate. `shared/night2/out_prioritization_v6.md`.
- **Z3 vesicle Accept with a physics gate (`n2-e22-zero`, done 01:58, audit PASS): the gate is not usable; v6 alone already meets the stated target by this script's measure.** "Bad" here = the accepted mask's Dice is below the 25th percentile of all masks in the *other* volumes of the same domain; on the unlabelled given volumes the truth is the vote of the left-out masks. At v6's Accept floor (0.748), v6 alone: given vesicles 0.0% bad (61% accepted, 14 vols; 66% on the 5 labelled), our 11 own models 7.0% bad (79% accepted), SynapseNet real labels 2.8% bad (72%). Adding the physics gate (z ≥ 0): own models 3.6% bad at 72%, but **SynapseNet 0% accepted**: the six physics checks, standardised on our `loop` volumes, reject every SynapseNet mask, so the gate does not carry to another lab's data. The pre-registered gate (≤ 10% bad at ≥ 35% coverage on all three) is met by plain v6, not by the physics gate. This "bad" line is not E22's (which gave 16–25% bad for multi-mask own-model vesicles); for v6's figure on E22's own terms, read Yoel's `yoel-v6-own-models` run when it ends. `shared/night2/out_vesicle_e22_zero_nn.md`.
- **Yoel's `yoel-v6-own-models` (team-run started by Will's chat at 00:11; not this runner's): lamella finished, vesicles hung, placenta not reached.** 12 of its worker processes were killed for memory (its 64 GB cap) between 00:28 and 00:35; from 01:24 its log stops at 33 vesicle volumes with the workers idle at 0% CPU, so its pool looks hung; its 3 h cap ends it at 03:11. Its outputs are cached per case, so starting the same request again (Will's chat, `team-run`) resumes; maybe with fewer workers than 8. **Lamella, read here without touching its files (v6 = the old judge on every row):** with 3 random masks of our own 8 models, balanced mode accepts 11% of 396 draws, and 50% of those are bad (95% interval 25–78%; bad = below the worst quarter of the given masks, 0.9957 right); cautious 6% accepted, 38% bad; with the given 3 masks, balanced 64% accepted, 3% bad. So the "known limit" in `AGENTS.md` holds for v6 too on lamella. `shared/night2/out_v6_own_models_lamella_partial.md`.
- **Judge v7 candidate (Rung 3, built early, 00:15–00:30): `shared/night2/judge_v7_zero_nn.py:judge_v7_zero_nn`.** It is `judge_v6_no_models` (no model files) plus only the three changes that passed their gates: EM-3 map for one lamella mask, EM-4 maps for exactly three distinct lamella masks, and the 5C guard for `object="other"` with ≥ 5 3D masks. Ranks, qualities, verdicts and reasons are v6's own (checked by `shared/night2/test_judge_v7.py`: ALL PASS on 6 `look` images × 1–4 masks and both labelled placenta volumes). Needs only numpy and scipy. `maskcheck check-judge`: 4/4 objects fit. Through Yoel's `eval_errormaps.py` on `check` it gives exactly the EM-3/EM-4 numbers above. Torture tests: 26/27; the one failure, `placenta_perm_invariance`, is v6's own (both `judge_v6` and `judge_v6_no_models` fail it today, although the judge-audit README says 27/27): on a made-up 3-mask placenta volume all three ranks are 0.0, the tie is broken by slot order, and the verdict goes from Accept (overlap 0.87) to Review (0.77) when the masks are reordered. Question for Yoel under Open questions in `AGENTS.md`. Not in the app: the team votes.
- **Judge v7 candidate, full scorecard (`eval_suite.py`, 03:44; `data/_work/night2/v7/suite.json`).** Lamella, 132 dev images: corrected mask first 72.0% per image, 61.7% per sequence (95% 48.9–74.0%): the same as v6, as its ranks are v6's. 3 model masks: balanced Accept 64.4% with 3.5% bad. Vesicles, 5 labelled: all 8 masks 0.976, 3 masks 0.50, 2 masks pair 56.7%, **1 mask 0.28**. Placenta, 2 labelled: all 10 masks 0.957, 3 masks 0.39, 2 masks 50%, **1 mask 0.01**. **What going weightless costs:** with one 3D mask, the day run's reference model (a model file) orders vesicles at 0.66 and placenta at 0.955 (`docs/notes/2026-12-16-day-run-ml-checks.md`); without it v7, like v6 without models, is near luck. Night 2 found no weightless replacement (Z2a/Z2b missed). So a zero-NN judge is fine for lamella and for several 3D masks, and not for one 3D mask.
- **Locked holdout script, written and NOT run:** `shared/night2/eval_holdout_locked.py` judges the 37 holdout images once with five named judges (v5, v6, v6 without models, v7 candidate, judge100) and reports corrected-mask-first per image and per sequence (95% interval), wrong pixels of the first mask, and pixels lost with 3 model masks. It refuses to run without `--team-yes` naming all four of us, and refuses a second run. Plumbing tested with `--dev-dry-run` on 8 dev images only (works, 50 s per image for all five judges; those numbers mean nothing).
- **Explorer:** Results tab has a Night 2 section and 10 new entries in the experiment list; deploy request added for Yoel.
- **Deviations (3, `shared/night2/deviations.md`):** `n2-em0`'s verbatim command used `--3d-split sealed`, which `eval_errormaps.py` does not accept; rerun as `n2-em0b` with `unlabelled`. `n2-e22-zero` runs with a 32 GB cap, not 48, to leave room for Yoel's 64 GB run. `n2-j100-audit` hit its 1 h cap with nothing saved; rerun with 3 h as `n2-j100-audit2`.

---

## 1. Strategic Mission: Why 100% Zero-NN Shipped Judge + Closed-Loop Proof Wins

- **Directly matches the judging rubric (`docs/notes/2026-11-30-event-rules-judging-past-winners.md`):**
  1. *"The simpler solution with strong domain knowledge would generally be valued higher"* + Kalinin: physics as gold standard, smallest amount of data, not big black-box models.
  2. **Zero fragility, zero leakage risk:** zero ONNX downloads, zero `onnxruntime` dependency, zero GT anywhere in training or inference, runs offline on any laptop in `< 2s`.
  3. **Past winners closed the loop:** right now `features-for-the-presentation.md` has to caveat *"no model was retrained"*. Running **Objective 4 (`closed_loop_lamella.py` + `closed_loop_synapsenet.py`)** on GPU proves our zero-NN QC tool measurably improves real downstream segmentation models!
- **All prior neural experiments stay valuable as honest ablation evidence:** `ves_loop`/`pla_loop` (`0.66`/`0.95`), `judge100` (`83%` on `model_1..3` vs our Track 0.4 own-model audit), SAM2/micro-sam/DINOv2/RCA (`0.39–0.71`), and `fred-gpu-ttt-lamella` (`55.7%`) tell the complete scientific story of *what we tested and why a zero-NN physics + statistical consensus judge won*.

---

## 2. Reconciliation of ALL Queued, Pending, Withdrawn & Open Items

| Item / Source | Status (21:55 UTC) | Overnight Disposition |
|---|---|---|
| **Consolidated Judge v6 (`113ece8b`)** (`workspaces/yoel/judge-audit/judge_v6.py`) | **DONE on `main`:** content dedup (`0/255` copy-immune), Fred 3–5m avg-rank, placenta `n>=6` **`0.957`**, vesicles `n>=6` **`0.976`**, lamella `72.0% / 61.7%` (`check 79.1% / 68.4%`), 4/4 `check-judge`, 27/27 torture | **Baseline locked at `113ece8b`.** Night 2 upgrades the weightless (`judge_v6_no_models`) path so **0 weights** are needed anywhere! |
| **`shared/compute/requests/yoel-v6-own-models.req`** | **Pending Will's yes** (pinned to `24a9909`) | **Rung 0 CPU (`n2-v6-own`):** run on `113ece8b` immediately for E22/E23 own-model baseline. |
| **`workspaces/yoel/judge-audit/eval_errormaps.py`** (6 balanced metrics) | **DONE at `113ece8b`:** lamella `look` measured (`3m AP=0.306, Top3=74.6%`; `1m wl AP=0.088, Top3=8.5%`) | **Rung 0 CPU (`n2-em0`):** complete 6-metric zero-NN before-table across all 3 datasets. |
| **Fred's `judge100` own-model audit** (`2026-12-16-overfitting-audit-recent-models.md`) | **Open** | **Rung 0 GPU (`shared/night2/judge100_own_audit.py`, 15m):** tests `judge100` vs zero-NN `judge_v6` on our 8 own lamella models (zero `model_1..3`). |
| **`tq.py` #4 (`vesicle-membrane-thickness`) + `PMC12296509` physics** | **Open** | **Built into `shared/night2/zero_nn_3d.py` & `vesicle_e22_zero_nn.py`!** (3D EDT bilayer thickness + Glynn `ConvexHull` sphericity + XY diameter + merged solidity + dark-shell contrast). |
| **`fred-human-clues-fullres.req` & `fred-gpu-ttt-lamella.req`** | **Withdrawn (19:10) / Done & dropped (20:07)** | **Closed — do NOT repeat.** |
| **`tq.py` #1 (`WL006/WL007` eye), #2 (`border-tolerance`), #3 (`A or B`), + `people-test/`** | **Open — human-only** | **09:00 UK morning human sprint** (all HTML kits ready). |
| **`tq.py` #6 (`synapse-net` install), #5 (`claude-look`), #7 (`VLM patches`)** | **Gated on Will/Yoel yes** | **Reserve-Only Ablations** (OFF unless explicitly approved and all primary tracks done). |

---

## 3. Proven Dead Ends & Saturated Metrics (DO NOT Repeat Tonight)

- **No pillars in the calculation** (0/15 vs random groups); **no image router** (level with shuffled features).
- **No SAM2 / micro-sam / DINOv2 / RCA** for 1-mask given-mask ranking (0.39–0.71).
- **No per-image lamella TTT-CNN** (`fred-gpu-ttt-lamella`), **no Lamella Bayes class priors** (`+ log P(k)` dropped locked `check` `79.1% → 64.2%`), and **no Fred `5ba27f8` `ws_fullres_clues.py` pilot tweaks on `v6_er16`** (Student-t, crack `-15`, $\sigma=1$, directional edges, local ring, GrabCut, enclosed islands, mask FFT, brightness-ramp offsets — all degraded 4m seq).
- **No 1-param symmetric STAPLE / iterative Soft-Dice / LOO voxel median for `k=3–5` vesicles**, and **no unregularized STAPLE at `k=5`** (Heywood collapse, solved in `113ece8b`).
- **No blind "Learn from my answers" auto-accept in the app** (dropped by Yoel after two adversarial audits).
- **Do NOT tune on 8-mask given vesicles (`0.976`, 4/5 best) or 10-mask given placenta (`0.957`, 2/2 best):** near ceiling with only 5 and 2 labelled volumes.

---

## 4. The 5 Primary Overnight Objectives (All Pre-Built in `shared/night2/`)

### Objective A (GPU #1 Priority — Rung 0/1): Closed-Loop Active Retraining Proof (`closed_loop_lamella.py` & `closed_loop_synapsenet.py`)
- **Why #1:** Proves our **zero-NN** QC system closes the loop — fine-tuning realistic lab models on only `K = 3, 5, 10` images prioritized 100% label-free by MaskCheck cuts held-out error faster than Random or Arrival order!
- **4A (`shared/night2/closed_loop_lamella.py`, GPU 24G, ~2.5h):** 5 sequence-grouped dev folds × 3 seeds × `K ∈ {3, 5, 10}` × 6 strictly paired strategies from identical `M0`: `random` (3 draws), `arrival`, `mc_worst_1m`, `mc_diverse_1m` (unsupervised scene clustering `ALIKE=0.85`), **`mc_diverse_patch`** (app-native ~15s top-3 blob quick-fix!), and `oracle`.
- **4B (`shared/night2/closed_loop_synapsenet.py`, GPU 24G, ~2h):** 3 seeds × `K ∈ {3, 5}` × 4 paired strategies on **56 real-label Cryo-ET SynapseNet tomograms** (`18` untouched `sealed` real-GT test vols), trained with Glynn et al.'s crisp-membrane `0.75 BCE + 0.25 Dice`.
- **0.4 (`shared/night2/judge100_own_audit.py`, GPU 16G, ~15m):** Tests supervised `judge100` vs zero-NN `judge_v6 @ 113ece8b` on our 8 own lamella models (zero `model_1..3`) — airtight evidence for why we ship zero-NN.

### Objective B (CPU #1 Priority — Rung 0/1): Close Every 3D Weightless Gap (`shared/night2/zero_nn_3d.py`)
- **Track Z1 — Close 3–5 Mask Placenta Gap Weightlessly (`0.33/0.53 → target >= 0.85`, 0 weights!):**
  - Screens 5 weightless methods on `sealed` (8 draws/vol, `k ∈ {3,4,5}`): `baseline_med_dice`, `fitw_vote_1third` (`fit_self^4 >= 1/3`), `unsupervised_gmm_scan` (volume-native 2-component intensity+local-std GMM on synchrotron micro-CT!), `fused_fitw_gmm`, and `avg_rank_gmm_fitw` (zero-NN Fred rule). Single-shot locked verification of the `sealed` winner on `WL011`/`WL019`!
- **Track Z2a — Close 1–2 Mask Placenta Gap Weightlessly:** Compares `fit_self` vs volume-native `P_gmm` vs `P_gmm + 3D physics` (largest-CC, interior voids, `fit_edge`) on ranking, 2-mask pair accuracy, AND 6-metric `eval_errormaps.py`!
- **Track Z2b — Close 1–2 Mask Vesicles Gap Weightlessly (Published `PMC12296509` + `tq.py` #4 Physics):** Replaces broken v5 checks with 6 exact physics checks standardized strictly on `loop` volumes: **Glynn et al. missing-wedge-robust `ConvexHull` sphericity**, **3D EDT bilayer shell thickness** (~3 px / ~5 nm), **XY diameter consistency** (`45.4 ± 2.2 nm`), **merged-vesicle solidity**, **fixed positive Z-continuity**, and **dark-shell vs lumen/cytosol contrast** — scored on ranking, 2-mask pair accuracy, AND weightless 1-mask physics error maps!

### Objective C (CPU #1 Priority — Rung 1): Zero-NN Error-Map Breakthroughs (`shared/night2/error_maps_zero_nn.py`)
All scored strictly by all 6 metrics in `workspaces/yoel/judge-audit/eval_errormaps.py` (following Rung 0 `EM-0` baseline):
- **`EM-1` (Placenta Asymmetric Bite-Aware Error Map, `n >= 6`):** `P_true = sigmoid(k*(cons_i - 1/3))` fused with volume-native `P_img`, replacing symmetric `|m_i - cons_i|` (`sealed` → single-shot `WL011`/`WL019`; target `23–39% → >= 65%` R@10% + huge AP/Top3 jump).
- **`EM-3` (Lamella 1-Mask Weightless Tiered Physics+Edge Map — Direct Zero-NN Replacement for `lam_l_s0.onnx`!):** Tier 1 (`0.96`) direct physical violations (`loose_lam`, `loose_pt`, non-crack `holes`, specks), Tier 2 (`0.55–0.85`) weak-edge borders + pure-core appearance mismatch, Tier 3 (`0.05–0.42`) smooth border-proximity decay (`look` → single locked `check`; target `Top3: 8.5% → >= 40%` while `R@10% >= 86%`!).
- **`EM-4` (Lamella 3-Mask Shared-Mistake Map):** Pure-core `1 - P_img` + physical violations evaluated on *all* pixels (breaking the `61.5%` `disp_2d`-only ceiling; `look` → single locked `check`).

### Objective D (CPU #1 Priority — Rung 1/2): Zero-NN Physics-Gated Vesicle E22 Own-Model Accept Rescue (`shared/night2/vesicle_e22_zero_nn.py`)
- Tests LOO-STAPLE / median overlap gated by Track Z2b vesicle physics (`hull_sphericity`, `bilayer_thick_3d`, `xy_diam`, `z_continuity`, `dark_contrast`) across given vesicles (`sealed` + `labelled`), **our 11 own vesicle models**, and **SynapseNet real labels** (fair leave-one-out bad line).
- Target: cut own-model vesicle bad-Accept from `16–25% → <= 10%` at `>= 35%` coverage — or establish the definitive zero-NN Risk-Coverage Pareto ceiling!

### Objective E (CPU — Rung 1/2): Prioritization & Cross-Modality `judge_general` on `113ece8b` (`shared/night2/prioritization_v6.py`)
- **5A:** Submodular diverse worst-Z-slice 3D prioritization (`dz >= 3`) vs naive top-K Z vs uniform Z (error exposure & distinct 3D error-blob discovery on Vesicles + Placenta).
- **5B:** Cost-aware `EVI-per-Second` vs `sure_then_big` vs `biggest` under a realistic Expert-Time Simulator (`A/B=2s`, `material=5s`, `0/10/20%` human error) on zero-NN `judge_v6 @ 113ece8b`!
- **5C:** **`judge_general` Automatic One-Sided Skewness Guard:** detects asymmetric subset/bite pools automatically (zero object name!) and switches `n >= 6` binary pools from STAPLE to deduped `fit_self^4 >= 1/3` vote (`Placenta 0.41 → >= 0.90` with `Vesicles 0.976` untouched!).

### Reserve Ablations & Bounded Post-Primary Work (Run ONLY After Objectives A–E Finish & Audit PASS!)
- **Bounded post-primary checklist & clean stop rule (Will, 17 Dec 00:25):** Follow `shared/night2/AFTER_PRIMARY.md` (full `judge_v7_zero_nn` scorecard incl. own models, EM-3 red-overlay calibration on `look`, 4A/4B failure-mode diagnostics, Reserve R1 below, Rung 4 figures + unrun holdout script + final report). Once done and pushed, `touch data/_work/night2/STOP` instead of spinning empty restarts until 08:30 UK.
- **R1 (CPU):** Offline stress-test of Attack-Proof Sequential Conformal Risk Control (RCPS) against all 11 attacks in `workspaces/yoel/design-critics/attack-learn.md` (for "Future Work" section only).
- **R2 (GPU, upper-bound ablation only — SKIP unless explicitly requested):** Neural reference ablation (`EM-2` 2D ONNX logit Z-smoothing, or `SynapseNet` external model `tq.py` #6 if Will approves install) — strictly to quantify the exact trade-off between zero-NN simplicity and heavy neural models.

---

## 5. Rung-by-Rung Timetable & Verbatim Launch Commands (21:55 → 08:30 UK)

| Rung | Window (UK) | Will GPU (RTX PRO 6000, 96 GB) | Will CPU (128 cores, 251 GB) | Pushed Output at Checkpoint |
|---|---|---|---|---|
| **0** | **22:00–00:30** | `n2-j100-audit` (15m) → **`n2-cl-lam`** (Objective 4A, 2.5h) **∥** **`n2-cl-syn`** (Objective 4B, 2h) | **`n2-v6-own`** (E22/E23 baseline, 1h); **`n2-em0`** (6-metric before-table, 20m); **`n2-z3d`** (Z1 & Z2, 1.5h) | E22/E23 & `EM-0` baselines, `judge100` audit, **Z1 (3–5m placenta) & Z2 (1–2m 3D) zero-NN results**, Objective 4A/4B running |
| **1** | **00:30–03:00** | **Objective 4A & 4B finish** (audit receipts + CIs!) | **`n2-em-zero`** (`EM-1`, `EM-3`, `EM-4`, 1.5h) **∥** **`n2-e22-zero`** (Zero-NN E22 rescue, 1.5h) | **Brief v1:** **Closed-Loop Active Retraining results (Lamella + SynapseNet real GT!)**, `EM-1/3/4` 6-metric error maps, Zero-NN E22 Risk-Coverage |
| **2** | **03:00–05:30** | Extra seeds / failure diagnostics for Objective 4 or Reserve R2 ablation if desired | **`n2-prio-gen`** (Objective 5A/5B/5C, 1h) + follow-up refinement on any near-miss in Z1/Z2/EM-1/EM-3 (strictly on `sealed`/`look`!) | **Brief v2:** 3D Z-slice & `EVI-per-Second` prioritization + `judge_general` skewness guard + refined zero-NN winners |
| **3** | **05:30–07:30** | — | Assemble clean **100% Zero-NN `judge_v7` candidate** (`shared/night2/judge_v7_zero_nn.py` — ONLY green winners!), run full `eval_suite.py` + `eval_errormaps.py` + `own_models.py` + 4/4 `check-judge` + 27/27 torture | **Brief v3:** Verified zero-NN `judge_v7` full scorecard vs `v5` & `v6 @ 113ece8b` |
| **4** | **07:30–08:30** | — | Run `audit_night2.py` (must PASS!), generate publication figures (Closed-Loop curves, Zero-NN 6-metric Error Maps, E22 Risk-Coverage), build unrun 1-command `eval_holdout_locked.py`, update `experiments.json` | **Final 08:30 Morning Report** + `audit_night2.py` PASS + figures + unrun holdout script on `main` |

### Exact Verbatim Launch Commands (Copy-Paste — Do Not Modify)
```bash
# GPU Priority #1 (Objective 4 Closed-Loop + Track 0.4 judge100 Audit)
shared/overnight/launch -n n2-j100-audit -m 32 -t 1 -g 16 -- uv run shared/night2/judge100_own_audit.py
shared/overnight/launch -n n2-cl-lam     -m 32 -t 3 -g 24 -- uv run shared/night2/closed_loop_lamella.py
shared/overnight/launch -n n2-cl-syn     -m 32 -t 3 -g 24 -- uv run shared/night2/closed_loop_synapsenet.py

# CPU Priority #1 (Baselines + 100% Zero-NN Judge Breakthroughs — run in parallel!)
shared/overnight/launch -n n2-v6-own   -m 64 -t 3 -- bash -c 'uv run workspaces/yoel/judge-v6/own_models.py run lamella 12 && uv run workspaces/yoel/judge-v6/own_models.py run vesicle 8 && uv run workspaces/yoel/judge-v6/own_models.py run placenta 4 && uv run workspaces/yoel/judge-v6/own_models.py report'
shared/overnight/launch -n n2-em0      -m 32 -t 1 -- uv run workspaces/yoel/judge-audit/eval_errormaps.py --judge workspaces/yoel/judge-audit/judge_v6.py:judge_v6_no_models --tasks lamella,vesicle,placenta --lam-split look --3d-split sealed
shared/overnight/launch -n n2-z3d      -m 48 -t 2 -- uv run shared/night2/zero_nn_3d.py
shared/overnight/launch -n n2-em-zero  -m 32 -t 2 -- uv run shared/night2/error_maps_zero_nn.py
shared/overnight/launch -n n2-e22-zero -m 48 -t 2 -- uv run shared/night2/vesicle_e22_zero_nn.py
shared/overnight/launch -n n2-prio-gen -m 32 -t 2 -- uv run shared/night2/prioritization_v6.py

# Mandatory Audit Check before EVERY push to main
uv run shared/night2/audit_night2.py
```

---

## 6. Pre-Registered Keep/Drop Gates & 09:00 UK Morning Sprint

| Component (all **100% Zero-NN**) | Baseline (`judge_v6_no_models @ 113ece8b`) | Pre-Registered Keep Gate | Fallback if Missed |
|---|---|---|---|
| **Z1: Placenta 3–5m Weightless** | `0.33 / 0.53` plain median Dice | `sealed` mean `k=3..5` `>= +0.15` AND locked `labelled >= 0.80` (0 weights!) | Keep `fitw_vote_1third` |
| **Z2a/Z2b: 1–2m 3D Weightless** | `0.10–0.27` v5 / `fit_self` | Clean lift on `sealed` (95% CI > 0) AND locked `labelled` (`ves >= 0.50`, `pla >= 0.80`) | Keep balanced `fit_self` + physics |
| **`EM-1`: Placenta Bite-Aware Map** | `23–39%` R@10%, symmetric map | `R@10% >= 65%` + higher AP & Top-3 on locked `WL011`/`WL019` | Keep `113ece8b` map |
| **`EM-3`: Lamella 1m Tiered Map** | `AP=0.088`, `Top3=8.5%`, `R@10%=87.2%` | `Top3 >= 40%` & higher AP on locked `check` while `R@10% >= 86%` | Keep E42 border band |
| **`EM-4`: Lamella 3m Shared Map** | `R@10%=61.5%`, `AP=0.306`, `Top3=74.6%` | Higher `R@10%` & AP on locked `check` with no Red Precision collapse | Keep `113ece8b` 3m map |
| **Z3: Zero-NN Vesicle E22 Rescue** | `16–25%` bad multi-mask on own models | Bad accepted `<= 10%` on given, own 11 models, AND SynapseNet at `>= 35%` cov | Keep `113ece8b` + publish Risk-Coverage proof |
| **Obj 4: Closed-Loop Active Retraining** | Unmeasured ("no model was retrained") | MaskCheck Diverse Worst-First beats Random (95% CI > 0) on Lamella and/or SynapseNet | Report exact learning curves honestly |
| **Obj 5: Z-Slices, `EVI`, `judge_general`** | `2.3×` Z-slice; `judge_general` `0.41` on placenta | Diverse Z-slice beats naive/uniform; skewness guard lifts placenta `0.41 → >= 0.85` with `ves 0.976` unchanged | Keep `113ece8b` |

### Morning Sprint at 09:00 UK (17 Dec)
1. **09:00–09:30:** Run `audit_night2.py`, read the **08:30 Morning Report**, vote YES/NO on promoting green zero-NN `judge_v7` upgrades into `shared/app/` (dropping ONNX weights completely if Z1/Z2/EM-3 pass!).
2. **09:30–10:00:** 30-min human sprint (`workspaces/yoel/people-test/` 15 min + `WL006/WL007` blind eye check 15 min).
3. **10:00:** Team votes YES to unlock the **37 lamella holdout images ONCE** → execute `eval_holdout_locked.py` across `{v5, v6@113ece8b, v7_zero_nn (if kept), judge100}` → lock all final numbers.
4. **10:30–22:00:** Finalize `shared/app/`, public demo, 2-minute video (highlighting **Zero-NN Physics+Consensus Judge + Closed-Loop Active Retraining Proof + Live Autonomous Lab Loop**), 2-page summary, public repo, and submit to `https://tally.so/r/rD64k2` well before **18 Dec, 05:00 UK**.
