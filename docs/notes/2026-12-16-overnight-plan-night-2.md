# Overnight Plan (Night 2, 16 to 17 Dec): High-Leverage Judging, Prioritization & Closed-Loop Experiments

_2026-12-16, 21:10 UTC, Yoel with Gemini. Source: full repo audit of `AGENTS.md`, `docs/decisions.md`, `docs/notes/2026-12-16-*`, `shared/compute/requests/`, `shared/test-queue/open/`, `workspaces/{will,yoel,fred,giorgia}/`, and Night 1/Day 2 results (`E1`–`E53`, `judge_v6`, `judge_v6_fixes`, `judge100`, `adaptive-triage`). Status: **ready for launch approval (Will + Yoel)**; orchestrated by Gemini overnight until **08:30 UK on 17 Dec**._

A rung-by-rung, memory-safe overnight experiment plan across Will's GPU/CPU workstation (RTX PRO 6000 96 GB + 128 cores, plus optional shared 48 GB RTX 6000s) and Yoel's CPU that clears every pending queue item and targets the six largest remaining breakthroughs in our **judging system**, **prioritization/triage system**, and **closed-loop retraining proof** ahead of the 17 Dec submission sprint (deadline 18 Dec, 05:00 UK).

---

## Morning brief

_To be overwritten (never appended) by the orchestrating Gemini session at the end of every rung and at least every 90 minutes, then pushed to `main`. Replaced at 08:30 UK by the final Night 2 Report._

- **Status (21:10 UTC):** Plan written and pushed; waiting for Will + Yoel go-ahead on execution mode (Autonomous workstation runner vs. pre-approved batch `.req`s) and Will's approval on pending items (`yoel-v6-own-models.req`, optional `synapse-net` install).

---

## 1. Strategic framing, deadline & hard guardrails

- **Timeline:** Now **21:10 UK (16 Dec)** → Hard experiment freeze **08:30 UK (17 Dec)** (**~11 hours** overnight). That protects all of 17 Dec for the **single locked 37-image lamella holdout run**, final `shared/app/` & 3D CSV integration, 30-min human checks (`people-test`, `WL006/WL007`), 2-minute video, 2-page write-up, and public repo release before **18 Dec, 05:00 UK** (17 Dec, 11:59 PM US Eastern).
- **What wins the rubric (`docs/notes/2026-11-30-event-rules-judging-past-winners.md`):**
  1. **Domain understanding, physical significance, and robustness** (not opaque black boxes),
  2. **Closing the loop** (past winners closed read → decide → act; right now our presentation notes *"no model was retrained"* — **Track 3 fixes that directly!**),
  3. **Clean, leak-free numbers on all four Challenge 1.8 deliverables**, with given-mask numbers first and own-model/cross-microscope verification beside them.
- **Hard guardrails (ZERO exceptions all night):**
  1. **37 lamella holdout images (`shared/splits/lamella_split.json`) stay 100% LOCKED.** Hard-assert `holdout` is never opened by any script.
  2. **Never download, match against, or train on Zenodo `21804785` (lamella source/weights), Zenodo `15322367` (Glynn et al. pretrained vesicle weights), or `S-BIAD4303` placenta mask files.** Reading published architecture/methods is allowed; downloading parent-study weights or masks is forbidden.
  3. **No model selection or hyperparameter tuning on the 5+2 labelled 3D volumes.** Always select/lock on `loop`/`sealed`, `own models`, or `SynapseNet` first, and score `labelled` at most **once** for a pre-registered finalist.
  4. **Lamella selection discipline:** tune/screen strictly inside Fred's 65-image `look` half (`workspaces/fred/failures/split.csv`) or inner CV folds; score at most the top 1–2 pre-registered finalists **once** on Fred's 67-image `check` half.
  5. **No silent overwrites:** never edit `shared/app/`, `workspaces/will/overnight/`, `workspaces/fred/`, `workspaces/giorgia/`, or existing lines of `docs/decisions.md`. Night 2 code lives in `workspaces/yoel/night2/` (or `workspaces/will/night2/` if run as Will's workstation session); outputs/caches in `data/_work/night2/` (git-ignored).
  6. **Workstation memory & process safety:** every heavy workstation job runs under `shared/overnight/launch` (or `workspaces/will/tools/team-run` / `safe-run`) with hard RAM/VRAM/time caps (`<= 4h` per job, per-case caching so restarts resume), keeping >= 48 GB RAM, >= 40 GB disk, and >= 8 GB VRAM free. Heavy jobs on Yoel's 16 GB Mac run under `lockf -k ~/Developer/mic-hackathon/data/_work/heavy.lock`.
  7. **Workstation file transfer rule (Will, 16 Dec):** model weights/data/outputs generated on Will's workstation stay in `data/_work/` until Will explicitly approves uploading/moving them. Small reports/CSVs/plots go to git as usual.

---

## 2. Reconciliation of ALL currently queued, pending, withdrawn & open items

Every single existing compute request, test-queue item, and recent proposal is explicitly accounted for below so nothing is dropped and nothing is duplicated:

| Item / Source | Current Status (21:10 UTC) | Overnight Disposition |
|---|---|---|
| **`shared/compute/requests/yoel-v6-own-models.req`** (E22/E23 own-model Accept on fixed Judge v6) | **Pending Will's yes** (pinned to `24a9909`, CPU 64G, 3h) | **Track 0.1 (Rung 0, top priority):** run immediately as our E22/E23 v6 baseline before any new Accept fixes. |
| **`judge_v6_fixes` E53** (`workspaces/will/dayrun/reference/judge_v6_fixes.py`: exact-copy dedup + Fred 3–5 mask avg-rank) | Vesicles DONE (`5m: 0.30 → 0.72`, `+0.42`, accepts `54%` vs `37%`); **Placenta E53 still running** | **Track 0.2 (Rung 0):** finish Placenta E53, check placenta `WL011` dedup interaction (`E40` vs continuous soft consensus), lock clean `judge_v6_1` baseline. |
| **`workspaces/yoel/one-mask/README.md`** (1-mask & 2-mask error-map precision/recall through app) | Lamella DONE (`19%` prec / `62%` rec / `15%` top-3); **Vesicles & Placenta with weights + 2-mask NOT measured** | **Track 0.3 (Rung 0):** run `measure.py` on vesicles + placenta (with `@loop` weights) and 2-mask across all 3 objects (~20 min). |
| **Fred's `judge100` overfitting check** (`docs/notes/2026-12-16-overfitting-audit-recent-models.md`) | **Open** (`AGENTS.md` for Will): test `judge100` on our **8 own lamella models** (zero `model_1..3` in pool) | **Track 0.4 (Rung 0, 15 min GPU):** score existing 5-fold `judge100` weights on `own_1..8 + proofread` to verify whether `judge100` generalizes beyond `model_1..3`. |
| **`fred-human-clues-fullres.req` ("Judge v7" hand-coded clues)** (`docs/notes/2026-12-16-human-vs-ai-lamella-puzzles.md`) | **Withdrawn by Fred (19:10 UTC):** 6 pilot rules on `energy_v6` all degraded `v6_er16` on `look` | **Accounted for — do NOT rerun withdrawn sweep.** Only 2 genuinely untested signals (**Hessian dark-ridge crack** & **Vacuum uniformity**) get a 5-min `look`-only check in Track 0.5; the *real* fix for Fred's 8/10 human wins is **Track 1A (full-res Image-Only Boundary Critic)**. |
| **`fred-gpu-ttt-lamella.req`** (per-image zero-GT TTT-CNN) | **DONE & dropped (20:07 UTC):** best `55.7%` vs v6 `60.9%` seq on `look` | **Closed — do not repeat.** Proved per-image fitting lacks cross-image boundary priors; motivates Track 1A cross-sequence training. |
| **`tq.py` #6: `does-synapsenet-s-own-cryo-vesicle-model-trained`** | **Open** (needs Will's yes to install `synapse-net` from GitHub, 2h GPU) | **Track 2B (Rung 2, gated on Will's 1-line yes):** external real-label cryo-ET vesicle model as a zero-shared-bias reference for E22! |
| **`tq.py` #4: `vesicle-membrane-thickness`** | **Open** (1–2h CPU; Giorgia's physics check) | **Track 2C / 5B (Rung 1, CPU):** implement pure 3D Euclidean-distance bilayer thickness (~3 px / 5 nm) + merged-vesicle watershed neck check; log physical numbers for Giorgia to review at 09:00. |
| **`tq.py` #1 (`WL006/WL007` by eye), #2 (`border-tolerance`), #3 (`A or B` human), + `workspaces/yoel/people-test/`** | **Open — human-only** (15–30 min each) | **Scheduled for 09:00 UK morning human sprint** (not overnight compute). All HTML kits are already built and ready. |
| **`tq.py` #5 (`claude-look-majority`) & #7 (`vision-model-on-lamella-patches`)** | **Open — needs paid API approval** | **Track 5C (Optional / OFF by default):** run ONLY if Yoel/Will explicitly approve ~$5–$10 API budget as an external VLM benchmark (never inside the local product). |

---

## 3. Proven dead ends & saturated metrics (DO NOT spend overnight compute here)

- **No pillars in the calculation** (beat random groups 0/15), **no image router** (level with shuffled features).
- **No SAM2 / micro-sam / DINOv2 / RCA** for 1-mask given-mask ranking (0.39–0.71, thoroughly tested in E1–E4, E11).
- **No per-image lamella TTT-CNN** (`fred-gpu-ttt-lamella`: 40–56% seq) and **no more single-feature hand-tweaks to `energy_v6`** (Student-t, $\sigma=1$, local ring, GrabCut, enclosed-islands, mask FFT, brightness-ramp offsets — all tested and dropped today).
- **No blind "Learn from my answers" auto-accept shipped in the app** (dropped by Yoel after two adversarial audits; we only run an offline research stress-test in Track 4D).
- **Do NOT chase 8-mask given vesicles (`0.976` Spearman, 4/5 best, 0.0014 lost) or 10-mask given placenta (`0.939` Spearman, 2/2 best, 0.0000 lost):** both are near ceiling with only 5 and 2 labelled volumes.

---

## 4. The 6 Overnight Experiment Tracks

### Track 0 (Rung 0, CPU + GPU, ~1 h): Backlog Clearance & Unified Baseline Lock
- **0.1 (`yoel-v6-own-models`):** Run `workspaces/yoel/judge-v6/own_models.py` (CPU 64G) to lock exact E22/E23 own-model Accept & ranking numbers for fixed `judge_v6` (`24a9909`).
- **0.2 (`judge_v6_1` consolidation):** Finish E53 Placenta; verify exact-copy content dedup (note: apply dedup to binary vesicles & multi-class/STAPLE, verify whether placenta `WL011` prefers deduped vs continuous soft consensus) + Fred's 3–5 mask average-of-ranks + 16-bit lamella Review guard; verify 27/27 torture & 4/4 `check-judge`.
- **0.3 (`one-mask` 3D + 2-mask completion):** Run `workspaces/yoel/one-mask/measure.py` on vesicles & placenta (with `@loop` weights) and 2-mask across all 3 objects so every row of `one-mask/README.md` is complete.
- **0.4 (`judge100` own-model generalization audit):** Run existing 5-fold `judge100` ONNX/PyTorch weights on pools of `{proofread, own_a, own_b, own_c}` sampled from our 8 own trained lamella fold models (zero `model_1..3` in pool!). Answers immediately whether `judge100` is genuinely image-grounded or tied to `model_1..3`.
- **0.5 (5-min `look`-only check of 2 untested Fred clues):** Test ONLY Hessian dark-ridge crack score & Vacuum intensity-uniformity variance on `v6_er16` (`look` half only; drop unless `>= +1.5 pts/seq` and 3-mask bad-accept `<= 4%`).

---

### Track 1 (GPU — PRIORITY #1, Rungs 1–3, ~4–5 h): Generalizable Full-Resolution Lamella Boundary & Error Critic (`Judge v7-Lamella`)

**The Opportunity:** Judge v6 hits `72.0% img / 61.7% seq` on 4-mask lamella, `0.896` 1-mask Spot AUROC, `80.1%` 2-mask accuracy, and only **`15%` Top-3 region precision** on 1-mask OOF error maps. Will's `judge100` jumped 4-mask picking to **`83.0%` seq**, proving massive headroom exists — **but `judge100` broke on real lab model pools** (`0.33` AUROC, `0.169%` px lost vs v6's `0.103%`) because 58% of its accuracy came from memorizing `model_1..3`'s disagreement pattern (`pool` mode). Meanwhile Fred's blind human review showed humans beat Judge v6 on **8/10 (80%) of 8-bit misses** purely from **full-resolution local boundary/image cues**!

**Experiments (all strictly inside 5 sequence-grouped dev folds; architecture/mix chosen ONLY on Fred's `look` half / inner folds; 37 holdout 100% untouched):**

- **1A — `BorderCritic` (Full-Resolution Image-Only Boundary & Pixel-Error Critic — ZERO Other-Mask Leakage!):**
  - **Input (1 mask at a time, NO other masks!):** full-resolution (`512×768` random border-centered crops at native 1× scale — NOT 8× downsampled!) stack of `[IQR_image, Sobel_grad_mag, local_std_3px, 5-class_mask_one_hot]` (8 channels).
  - **Model (deliberately DIVERSE from published `FPN + EfficientNet-B6`):** Compact **full-resolution skip-connection U-Net** (e.g., pretrained `ResNet34` or `ConvNeXt-Small` encoder + native-res decoder, ~2.5–12M params, distilled to ~10–15 MB ONNX, `< 0.8s` CPU/img) — **avoiding FPN's `1/4`-stride upsampling and `AM-seg`'s `6×` crack loss weight `(1, 4, 3, 6, 2)`** so our critic does not mirror `model_1..3`'s stray-crack and rounded-edge blind spots! Uses **two joint heads**:
    1. **Per-pixel error map head `P_err(y, x)`:** supervised by `mask != truth` (focal BCE + soft Dice over disputed/border bands + interior mistakes) across **diverse masks**: `{proofread, model_1..3, own_1..8, synthetic_boundary_jags/crack_truncations/vacuum_leaks}`.
    2. **Mask-level quality score head `s(mask)`:** error-attention-pooled over predicted-mistake & border pixels, trained with **pairwise accuracy-margin ranking loss** across ALL mask pairs (including `own_i` vs `own_j` and `model_i` vs `model_j` — NOT just `proofread` vs `models`!).
  - **Why this is a breakthrough:** Because it never sees the other masks, it **cannot cheat via `model_1..3` disagreement signatures**. It is forced to learn pure image-to-mask physical fidelity (sharp vacuum edges, crack extensions, straight Pt lines, uniform vacuum) and unlocks **all 4 deliverables simultaneously**:
    - 1-mask Spot AUROC: **`0.896 → >= 0.93`**
    - 2-mask pairwise accuracy: **`80.1% → >= 87%`**
    - **1-mask Error-Map Top-3 Region Precision (OOF):** **`15% → >= 45–60%`** (suppressing 1-px normal boundary wobble so interactive 1-mask review actually works!)
    - 3-mask lab pixels-lost: **`<= 0.085%`** (beating v6's `0.103%`!) + 4-mask proofread Top-1 jump!
- **1B — `ErrMapNet-Mix` (Diverse-Pool Disputed-Pixel U-Net, generalizing `learned_errmap.py`):**
  - Train multi-task `UNet` (pixel BCE + accuracy ranking + `LISTW`) on **randomized pools of size 2–5** drawn from `{proofread, model_1..3, own_1..8}` (50% pools WITHOUT proofread, simulating real labs!).
  - **Strict Leave-Model-Family-Out (LMFO) verification:** train on `own_1..6` + perturbed proofread, test on `model_1..3` and unseen `own_7..8` (inside held-out sequence folds!) to prove true architecture-agnostic generalization.
- **1C — Interpretable Hybrid (`v6 + BorderCritic`):**
  - Keep Fred's one-piece rule + v6's pure-core `energy_v6`, combine with calibrated `BorderCritic` disputed-region log-odds.
  - **Keep Gate (locked single `check`-half test):** keep ONLY if it beats `judge_v6` by **`>= +5 pts/seq`** (95% CI > 0) on 4-mask proofread **AND** matches or beats `judge_v6` on 3-mask lab pixels-lost, 3-mask Accept (`<= 4%` bad), and 8-own-model ranking!

---

### Track 2 (GPU + CPU — PRIORITY #1, Rungs 1–3, ~4–5 h): Breaking the 3D 1-Mask Wall (`0.66 → 0.80+`), Lifting Placenta Error Maps (`23% → 65%+`), & Solving E22 Own-Model Accept

**The Opportunity:** Our three biggest 3D weaknesses are (1) 1-mask vesicle ranking (`0.66` vs `0.98` with 8 masks), (2) Placenta error-map Recall@10% (`23%` multi-mask / `42.3%` 1-mask — weakest row in `best-results-by-deliverable.md`!), and (3) E22 own-model vesicle Accept (`16–39%` bad vs 10% target).

- **2A — Diverse Paper-Informed 3D/2.5D STAPLE-Distilled Reference Ensemble (`Ref3D-Ens`, strictly `loop` volumes, 0 GT labels, 0 external weights from `zenodo.15322367`!):**
  - Train 3 architecturally distinct models strictly on `loop` volumes using **Active-Region STAPLE soft targets** (vesicles) and **Image-Coupled Soft Consensus** (placenta), with cryo-ET/CT realism augmentations — combining **pretrained-encoder accuracy** (from the published Volume Segmantics papers) with **deliberate architectural diversity** (to avoid mirror-bias):
    1. **`Aniso3D-UNet`:** true 3D anisotropic encoder-decoder (`(1,3,3)` + `(3,3,3)` kernels) capturing 3D spherical vesicle continuity & 3D villous connectivity (architecturally independent of Volume Segmantics' 2D networks!).
    2. **Vesicles — `Pretrained-ResNet50-2.5D` (`0.75 BCE + 0.25 Dice`, XY 3–5 slices, NO 3-axis):** matches Glynn et al.'s `PMC12296509` crisp-membrane BCE-heavy loss (preventing shell over-thickening) and respects Z missing-wedge anisotropy (E18 proved 3-axis collapses to `0.26` on vesicles!).
    3. **Placenta — `TriPlanar-ConvNeXtV2/ResNet-2D` (3-axis XY/XZ/YZ merged, `0.3 BCE + 0.7 Dice`):** matches `S-BIAD4303` / Volume Segmantics (E18 already showed 3-axis won 5/5 folds on isotropic `0.81 µm` placenta!) AND emits a **FREE tri-planar axis-disagreement map `std(P_XY, P_XZ, P_YZ)`** as an extra 3D epistemic uncertainty signal!
    4. **`MultiScale-2.5D-DilatedUNet`:** atrous pyramid for global context (spots misplaced smooth blobs & missing placental chunks).
  - Outputs BOTH calibrated mean probability **`P_ens`** AND cross-architecture epistemic uncertainty **`U_ens = std(P_k)`** (plus tri-planar axis variance on placenta)!
  - **Placenta Error-Map Upgrade:** fuse `|M - P_ens|` with v6's pure-core `image_posterior_bite_map` (`p_img > 0.7 & M == 0`) to detect one-sided shared missing chunks ("bites") that plain disagreement misses!
  - **Targets (selected strictly on `sealed`, checked ONCE on `labelled` + `own 11 models` + `SynapseNet`):**
    - Vesicles 1-mask Spearman: **`0.66 → >= 0.78`** (2-mask Dice lost cut by `>= 30%`)
    - Placenta Error-Map Recall@10%: **`23–42% → >= 65%`** (multi-mask & 1-mask)
    - Distill winning ensemble into a single compact student ONNX (`<= 25 MB`, `< 2.5s` CPU/vol) if ensemble latency exceeds app budget.
- **2B — SynapseNet External Cryo-ET Reference Check (`tq.py` #6, gated on Will's 1-line yes to install `synapse-net`):**
  - Run SynapseNet's pretrained cryo-ET vesicle model (trained on external real labels — zero overlap with our volumes or vote) on all 47 vesicle tomograms.
  - Repeat E12 (given masks) and E22 (our 11 own models): **does a real-label external model avoid our U-Net's shared bias and bring own-model vesicle Accept bad-rate `<= 10%`?**
- **2C — Physics + Uncertainty-Gated E22 Own-Model Accept Rescue (CPU + GPU):**
  - Test two zero-label domain-grounded gates on top of `Ref3D-Ens` + LOO-STAPLE (calibrated via Leave-One-Model-Family-Out on our 11 own models + given masks + SynapseNet real labels):
    1. **Uncertainty-Discounted Soft Dice (`UD-Dice`) + Published Vesicle Physics Penalty (`tq.py` #4 + `PMC12296509`):** discount voxels where `U_ens` is high or membrane contrast is weak, and gate out masks violating **3D Euclidean-distance shell thickness** (lipid bilayer ~5 nm / ~3 px, catching the 11/15 too-thick bad masks), **Glynn et al.'s missing-wedge-robust `ConvexHull` sphericity** (`scipy.spatial.ConvexHull`, handles open polar caps where raw 3D closedness fails!), **XY-diameter consistency** (`45.4 ± 2.2 nm` / ~26–29 px at `15.84 Å`), or **3D watershed merged-vesicle neck ratio**.
    2. **Cross-Family Stability + Physics Abstention Gate:** Accept only if overlap `>= floor` AND `0` physical/uncertainty anomaly flags fire (shell thickness, Z-continuity jump, boundary contrast).
  - **Keep Gate:** Either cut own-model vesicle bad-accept rate from **`21–39% → <= 10%`** at `>= 35%` coverage on BOTH given AND own models (and `<= 10%` on SynapseNet real labels!), **OR** publish the exact cross-dataset Risk-Coverage Pareto curve proving where zero-shot Accept fundamentally hits a ceiling.

---

### Track 3 (GPU — GRAND-PRIZE DIFFERENTIATOR, Rungs 2–4, ~3–4 h): Closed-Loop Active Retraining Proof ("We Closed the Loop!")

**Why this matters most for winning:** Past hackathon winners (`2026-11-30-event-rules-judging-past-winners.md`) won by **closing the loop**. Today `features-for-the-presentation.md` has to caveat: *"Not tested: whether retraining on them helps"* and *"no model was retrained"*. Running this overnight turns a caveat into our **strongest headline result**!

- **3A — Closed-Loop Active Fine-Tuning on Lamella (5-Fold Sequence-Grouped CV × 3 Seeds, 0 Holdout!):**
  - Start from a realistic initial lab model (2D U-Net trained on only 20% of training-fold sequences — simulating a newly deployed model with ~1–2% pixel error).
  - Present the remaining ~80% training-fold sequences as an unlabeled incoming microscope stream.
  - Budget **`K = 3, 5, 10` expert-reviewed images** to fine-tune the model; evaluate held-out pixel error, worst-decile error, and crack/boundary F1 on the untouched validation fold!
  - Compare **5 prioritization strategies**:
    1. `Random` (baseline)
    2. `Arrival / Chronological` (standard workflow)
    3. `MaskCheck Worst-First` (`judge_v6` quality score / `correct-first.csv`, 100% label-free!)
    4. `MaskCheck Diverse Worst-First` (worst image per milling scene + dark/crack condition stratification — avoids wasting budget on near-duplicate frames of one sequence!)
    5. `Oracle Worst-First` (true worst K images via hidden GT — upper bound)
  - **3A-Patch (App-Native Loop Test!):** Repeat `MaskCheck Diverse Worst-First` using **ONLY the quick A/B patch-corrected masks** (`results/approved/` — fixing only the top sure places in ~15 seconds/image instead of 20 minutes of full manual relabelling!) to prove our exact app workflow improves models at a fraction of the expert cost!
- **3B — Closed-Loop Active Fine-Tuning on 3D Cryo-ET SynapseNet (REAL GROUND TRUTH, 55 Tomograms!):**
  - Train initial 2D/2.5D vesicle U-Net on 6 tomograms; stream 30 unlabeled tomograms; select **`K = 3, 5` tomograms** via `Random` vs `Arrival` vs `MaskCheck Worst-First` (`judge_v6` + `Ref3D-Ens` uncertainty) vs `Oracle`; fine-tune and score held-out **real-label Dice** on 19 untouched SynapseNet tomograms!
- **Keep Gate & Output:** Generate publication-ready learning-curve plots (`data/_work/night2/figs/closed_loop_*.png` + summary CSV/markdown) quantifying **error reduction per expert minute** (with 95% fold/tomogram CIs).

---

### Track 4 (CPU — Will 128 Cores + Yoel Mac 16 GB, Rungs 1–4, ~5 h in parallel): Next-Generation Prioritization & Human-in-the-Loop Triage

Runs completely on CPU in parallel with GPU Tracks 1–3, directly upgrading Deliverable 4 and the app's prioritization engine:

- **4A — Full Judge v6 Prioritization Re-Benchmark (Yoel Mac / Will CPU, ~45 min):**
  - Re-run `workspaces/yoel/review-order/` (`EVAL.md`, `EVAL-2.md`) and `workspaces/yoel/adaptive-triage/` (`Tests 1–5`) on **Judge v6 / v6.1** (and **Track 1A `BorderCritic` error maps**) so every single presentation & write-up number reflects our actual shipped judge (not v5!).
- **4B — Cost-Aware `EVI-per-Second` & Submodular 3D Z-Slice Prioritization (Will CPU / Yoel Mac, ~90 min):**
  - Build a realistic **Expert-Time Simulator** (A/B click = 2s, material pick = 5s, draw = 15s, 3D Z-slice inspect = 4s; human error rates 0%, 10%, 20% + blind A/B lift).
  - Test **3 targeted upgrades** across Lamella (1-mask & 3-mask), Vesicles (1-mask & 8-mask), Placenta (1-mask & 10-mask), and SynapseNet (real labels):
    1. **`EVI-per-Second`** (`P(mistake) × fixable_area × P(human_right) / est_seconds`) vs `sure_then_big` and `biggest-first`.
    2. **Submodular Diverse Worst-Z-Slice Selection (3D volumes):** pick K = 3, 5 Z-slices maximizing distinct error mass with minimum separation $\Delta z \ge 3$ (prevents showing 5 adjacent slices of the same bubble). Target: lift Top-5 Z-slice error exposure from **`2.3× → 3.5–4.5×`** uniform spacing on vesicles and **`1.5× → 2.5×`** on placenta!
    3. **1-Mask Interior-Core Region Filtering (`workspaces/yoel/one-mask` fix):** morphologically suppress 1–2 px boundary jitter and rank interior error cores + physical violations (`loose_lam`, `loose_pt`, `holes`) on OOF 1-mask maps (both `lam_l_s0` folds and Track 1A `BorderCritic`). Target: lift **1-mask Top-3 region precision from `15% → >= 50%`**!
- **4C — Cross-Modal Scene/Batch Overview & Condition-Aware Queue Scheduling (CPU, ~90 min):**
  - Extend `adaptive-triage` Test 5 (**Scene Overview After Accept**, zero unseen accepts) beyond single-mask lamella to:
    1. **Multi-mask Lamella Review queues** (3 models),
    2. **3D Tomogram Batch Grouping** on SynapseNet + Vesicles + MitoEM (lightweight image-descriptor cosine similarity grouping similar SNR/defocus/contrast tomograms),
    3. **Condition-Aware Queue Boost** (`worst-first` + `Rank-CUSUM` drift + `cond_dark`/low-SNR/high-uncertainty boost): measure time-to-catch for **shared-error failures** where all models agree on a dark/corrupted image!
- **4D — Mathematically Provable, Attack-Proof Active Deferral (Offline Research Benchmark, CPU, ~60 min):**
  - Respecting Yoel's decision (`docs/decisions.md`, 16 Dec) NOT to ship blind auto-accept in the app, test **Exact Clopper-Pearson / Sequential Betting Conformal Risk Control (RCPS)** with **mask-content hash dedup + model-epoch binding + Rank-CUSUM drift reset** against **all 11 adversarial attacks in `workspaces/yoel/design-critics/attack-learn.md`** across all 5 datasets.
  - Outcome: rigorous "Future Work / Provable Next Step" section with 11/11 attack-survival table!

---

### Track 5 (CPU + Optional API, Rungs 3–4, ~1.5 h): Cross-Modality Generalization (`judge_general`) & Microscopy Physics Audit

- **5A — `judge_general` 4-Modality & Robustness Stress-Test (CPU, ~45 min):**
  - Evaluate `judge_v6_1` (`--object other:...`) on **SynapseNet** (cryo-ET, real labels), **MitoEM** (6 tissues EM mitochondria, real labels), **DSB 2018** (fluorescence nuclei, real labels), and synthetic corruptions (noise, blur, contrast drift, 8% shift, wrong-image swap, 0/255 copy, 16-bit).
  - Test an **Automatic One-Sided Skewness Guard** inside `judge_general`: when `n >= 5` binary masks show heavy one-sided under-segmentation skewness (like placenta bites, where plain STAPLE drops to 0.41), automatically switch from STAPLE to Image-Coupled Soft Dice without needing an object name!
- **5B — Microscopy Physics Numbers for Giorgia & Write-Up (CPU, ~30 min):**
  - Export exact physical distributions across all 3 datasets + SynapseNet + MitoEM (vesicle bilayer shell thickness in px/nm, sphericity, merged-neck ratio, lamella layer order/connectivity/holes, placental villous Euler/connectivity & bite geometry) with clean "any object" vs "object-specific" tags.
- **5C — Optional External VLM Benchmark (`tq.py` #5 & #7 — OFF by default!):**
  - Only if Yoel or Will explicitly approves ~$5–$10 API budget: run blind Gemini Vision / Claude on Fred's 12 hard lamella puzzles + 50 disputed patches (`>= 20 px`) and WL006/WL007 majority check, strictly as an **external benchmark comparison** in the write-up ("our 10 MB local model runs in 1s offline and matches/beats frontier VLMs").

---

## 5. Rung-by-Rung Timetable & Resource Allocation (21:30 → 08:30 UK)

Every rung ends with verified numbers pushed to `main` and a rewritten **Morning brief** at the top of this file. If a job overruns `2×` its expected time, park it cleanly in `results.tsv` and advance — **never skip the push at the end of a rung**.

| Rung | Window (UK) | Will GPU (RTX PRO 6000, 96 GB) | Will CPU (128 cores, 251 GB) | Yoel Mac CPU (8 cores, 16 GB) | Pushed Output at Checkpoint |
|---|---|---|---|---|---|
| **0** | **21:30–22:30** | **0.4** `judge100` own-model audit (16G, 15m) → start **1A** `BorderCritic` fold-0 smoke + **2A** `Ref3D-Ens` data prep | **0.1** `yoel-v6-own-models.req` (64G, 1h); **0.2** E53 placenta + `judge_v6_1`; **0.3** `one-mask` 3D+2m | **0.5** 2 untested Fred clues (`look` only, 5m); prep **4A** scripts | Complete Judge v6/v6.1 E22/E23 & `one-mask` baseline + `judge100` audit verdict |
| **1** | **22:30–01:00** | **1A** `BorderCritic` 5-fold CV (24G, 2h) **∥** **2A** `Ref3D-Ens` Vesicles & Placenta on `loop` (28G, 2.5h) | **5B** Vesicle bilayer thickness & physics (32G, 30m); **4B** 3D Z-slice & 1-mask region filter (32G, 1.5h) | **4A** Judge v6 `review-order` + `adaptive-triage` re-benchmark | **Brief v1:** `Ref3D-Ens` `sealed` 1-mask + placenta error map jump; `BorderCritic` 1m/2m/3m/4m OOF; 3D Z-slice gains |
| **2** | **01:00–03:30** | **1B** `ErrMapNet-Mix` LMFO (24G, 1.5h) **∥** **3A** Closed-Loop Lamella Retraining 5-fold + A/B patch loop (24G, 2h); **2B** SynapseNet ref if approved (16G, 45m) | **2C** E22 Physics+Uncertainty Accept Rescue (48G, 1.5h) | **4C** Cross-modal Scene Overview (3D + multi-mask + drift/dark boost) | **Brief v2:** Closed-Loop Lamella Retraining curves; E22 Accept rescue Risk-Coverage; `ErrMapNet-Mix` LMFO results |
| **3** | **03:30–06:00** | **3B** Closed-Loop SynapseNet 3D real-label Retraining (28G, 2h) **∥** **1C** Locked single `check`-half check of top finalist + **ONNX export/distill** (20G, 1h) | **5A** `judge_general` 4-modality + skewness guard (32G, 45m); **4D** RCPS 11-attack stress test (16G, 1h) | Re-run **4A/4B** with winning Track 1A/2A error maps | **Brief v3:** Closed-Loop 3D SynapseNet real-label proof; locked `check`-half & `sealed` winners; ONNX latency/size |
| **4** | **06:00–08:30** | Final verification runs (`eval_suite.py`, `own_models.py` on `judge_v7` candidate) | Generate all publication figures, update `experiments.json`, build 1-command `eval_holdout_locked.py` (**DO NOT RUN**) | End-to-end CPU latency check on Mac (`< 2s/img`, `< 3s/vol`) + `maskcheck check-judge` | **Final 08:30 Morning Report**, `judge_v7` candidate + figures + ready-to-approve holdout command pushed to `main` |

*(Note: If Will also allocates any of the **three shared 48 GB RTX 6000 cards**, assign Track 2A Placenta, Track 3A seeds, and Track 3B SynapseNet to those cards — cutting Rungs 1–3 wall-clock time nearly in half and leaving Rung 4 with 2+ hours of reserve for extra seeds and failure galleries!)*

---

## 6. How Gemini orchestrates the run (two clean modes)

Pick whichever mode matches Will's comfort level tonight:

### Mode A (Recommended — Autonomous Workstation Orchestrator + Local Mac CPU Companion)
1. Will approves this plan once and launches a headless Gemini orchestrator in a dedicated worktree on his workstation (e.g., `mic-hackathon-night2`, branch `will/night2` or `yoel/night2`) with the same safety wrapper as Night 1/Day 2 (`shared/overnight/launch` + keepalive, `STOP` file at `data/_work/night2/STOP`).
2. Every GPU/CPU workstation job launches ONLY through `shared/overnight/launch -n NAME -m GB -t HOURS [-g GPU_GB] -- uv run ...`.
3. In parallel, Yoel's Gemini session runs CPU Track 4 (`4A`, `4B`, `4C`, `4D`) on Yoel's Mac under `lockf`, syncing `main` every 30 min and synthesizing results with the workstation runs into `Morning brief`.

### Mode B (Pre-Approved Batch `.req` Mode via `shared/compute/requests/`)
1. Tonight before bed (~21:30–22:00 UK), Yoel's Gemini writes clean, self-contained scripts into `workspaces/yoel/night2/` and pushes **4–5 batched `.req` files** (`yoel-n2-track0.req`, `yoel-n2-track1-lamella.req`, `yoel-n2-track2-3d.req`, `yoel-n2-track3-closedloop.req`, `yoel-n2-track5-general.req`, plus already-pending `yoel-v6-own-models.req`).
2. Will checks & approves the batch once via `workspaces/will/tools/team-run` (all memory/VRAM/time capped).
3. Yoel's Gemini runs Track 4 locally on CPU, monitors `shared/compute/results/` as each workstation job completes, synthesizes findings, builds the `judge_v7` candidate, and writes the 08:30 UK report.

---

## 7. Pre-registered Keep/Drop Gates & 09:00 UK Morning Decision Sheet

Nothing enters `judge_v7` or `shared/app/` unless it passes its quantitative gate **without any leakage**:

| Component | Baseline (`judge_v6` / `v6_1`) | Pre-Registered Keep Gate | Fallback if Missed |
|---|---|---|---|
| **Lamella `BorderCritic` / `v6+BC`** | 4m `61.7%` seq (`check 68.4%`), 3m `0.103%` lost, 1m AUROC `0.896`, 1m top-3 prec `15%` | `>= +5 pts/seq` on `check` (CI > 0) **AND** 3m lost `<= 0.103%` **AND** 3m Bal bad `<= 4%` (or keep **1-mask error map alone** if top-3 prec `>= 40%`!) | Keep `judge_v6_1` for ordering; report `judge100` audit honestly |
| **3D `Ref3D-Ens` (`ves` / `pla`)** | 1m ves `0.66`, pla err-map rec `23–42%` | Ves `sealed` `>= +0.06` (CI > 0) and `labelled >= 0.75`; Pla err-map rec@10% `>= 60%` OOS; ONNX `<= 25 MB` | Keep `@loop` `u2d_s0` + `judge_v6_1` |
| **E22 Own-Model Vesicle Accept Fix** | 16–39% bad accepted on own models | Bad accepted `<= 10%` on given, own 11 models, AND SynapseNet at `>= 35%` coverage | Keep `judge_v6_1` + publish definitive Risk-Coverage theorem |
| **Closed-Loop Active Retraining** | Unmeasured ("no model was retrained") | MaskCheck Diverse Worst-First beats Random on held-out error (95% CI > 0) on Lamella and/or SynapseNet | Report exact learning curve honestly (still proves loop works!) |
| **Prioritization (`EVI`, Submodular Z-Slice, 1m Core Filter)** | `sure_then_big`, 2.3× Z-slice, 15% 1m top-3 prec | Beats `sure_then_big` / uniform Z-slice cleanly with 95% CI > 0 on realistic expert-time simulator | Keep `sure_then_big` + `worst-first` + Scene Overview (verified on v6!) |
| **`judge_general` Skewness Guard** | Plain STAPLE at `n >= 5` (weak on one-sided bites) | Fixes one-sided pools (`0.41 → >= 0.80`) with zero regression on SynapseNet / MitoEM / DSB 2018 | Keep `judge_v6_1` general path |

### Morning Sprint at 09:00 UK (17 Dec — Humans Take Over, Submission Freeze Path)
1. **09:00–09:30:** Read the **08:30 Morning Report**; team votes YES/NO on promoting any green `judge_v7` upgrades into `shared/app/` and regenerating 3D CSVs if anything beat `v6_1`.
2. **09:30–10:00:** Run the **30-min human sprint** (`workspaces/yoel/people-test/` 15 min + `WL006/WL007` blind eye check 15 min).
3. **10:00:** **Team votes YES to unlock the 37 lamella holdout images ONCE** → execute `eval_holdout_locked.py` across `{v5, v6, v6_1, v7 (if kept), judge100}` → lock all final numbers in `2026-12-16-best-results-by-deliverable.md` and `shared/explorer/web/explain.json`.
4. **10:30–22:00:** Finalize `shared/app/` & public demo deploy, record the 2-minute video (including the Closed-Loop Retraining + Live App + Loop film!), polish the 1–2 page summary, publish clean public repo, and submit to `https://tally.so/r/rD64k2` well ahead of **18 Dec, 05:00 UK**.
