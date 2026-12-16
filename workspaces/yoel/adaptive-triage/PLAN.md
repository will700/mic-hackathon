# Phase 1 Plan: Testing 4 Adaptive Triage & 3D Region Prioritization Mechanisms

_2026-12-16, Yoel with Gemini. Status: plan fixed before running Phase 1 experiments. Results go in `README.md`._

We test four concrete prioritization upgrades beyond plain `worst-first` on real score tables and labelled 3D volumes, to see which actually earn a place in the app and write-up (and which should be dropped).

## Shared rules
- **Always report workload AND safety together:** reviews needed, avg live waiting queue, bad-among-accepted (with 95% bootstrap CIs), and bad-mask wait time.
- **No holdout leakage:** Lamella uses only the 132 `dev` images from `workspaces/will/overnight/design`.
- **Unsupervised clusters only:** Lamella `group` comes from the 64×48 thumbnail similarity (`≥ 0.85`), matching `shared/app/mask_inbox/models.py` (no ground-truth labels).

## Test 1: Blocking-Outlier Re-check (Independent streams)
- **Hypothesis:** Under 10–20% human error, a single false "bad" click at a high score pins `cut_of` (`(bad + 0.5)/(n + 1) <= 0.10`) upward and blocks auto-accept for many higher-scoring waiting images. Detecting when 1 high-score "bad" answer (scoring above ≥2 confirmed "good" answers) is single-handedly holding back ≥`M` waiting images (`M = 3, 5`) and prompting a 1-click re-check recovers auto-accept without raising bad-among-accepted.
- **Data:** `SynapseNet` (55 vols, real labels), `Mitochondria` (21 vols, real labels), `Vesicles` (42 vols, vote), `Placenta` (16 vols, vote). 1 review per 4 arrivals, 10% and 20% human error.
- **Honesty check:** Test BOTH independent human slips (re-check fails independently at rate `e`) AND 50%-persistent human mistakes (half of errors repeat on re-check).
- **Success bar:** Reduces total reviews or avg live queue vs `worst` (95% CI off 0) on ≥2 of 4 sets (including SynapseNet), while keeping bad-among-accepted within +1.5 pp of `worst` (and ≤10% on SynapseNet & Mito).

## Test 2: Guarded Scene Canary (Lamella milling sequences)
- **Hypothesis:** Checking the worst-scoring waiting frame of the largest waiting scene (`size >= 2`) cuts the live waiting queue ~3× vs `worst`, and adding a guard (score floor or 2-frame check for big scenes) keeps bad-among-accepted ≤ `worst` + 1 pp.
- **Data:** Lamella 132 dev images (42 scenes), 3 given models one at a time (and 8 own models separately), under `random` and `sequence-burst` arrivals, 1 review per 4 arrivals, 10% human error.
- **Variants:** `arrival`, `worst`, `canary_1` (1 worst-frame canary clears scene), `canary_1_floor` (only clear if canary score ≥ 25th pct of seen scores), `canary_2` (require 2 good frames for scenes with ≥3 waiting), `canary_1_safe` (only clear waiting frames scoring ≥ canary's score — since the canary was the worst frame, all other waiting frames in that scene already score ≥ canary; also test clearing future arrivals only if score ≥ canary!).
- **Success bar:** Cuts avg live queue by ≥40% vs `worst` (95% CI off 0) AND holds bad-among-accepted ≤ `worst` + 1.0 pp.

## Test 3: Online Drift / Change-Point Promotion (Microscope shift)
- **Hypothesis:** When microscope/model quality suddenly degrades mid-stream, an online CUSUM / rolling z-drop detector on incoming judge scores flags a Drift Alert and promotes the worst recent post-drift frame immediately, catching the shift faster than `arrival` (and matching or beating `worst` under backlog) with low false alarms on stationary streams.
- **Data:** `SynapseNet`, `Mitochondria`, `Vesicles`, `Placenta`, `Lamella` under:
  1. Stationary random stream (measure false alarm rate).
  2. Step-shift drift at 60% of stream (first 60% mostly good, last 40% mostly bad).
  3. Sudden 8-frame bad burst injected mid-stream.
- **Metrics:** Arrivals until first bad post-drift frame is shown to human, mean bad wait time, false-alarm rate on stationary streams.
- **Success bar:** Catches step-shift / burst drift in ≤ half the arrivals of `arrival` (and improves on or matches `worst`), with <15% false-alarm rate on stationary streams.

## Test 4: 3D Disputed-Region Prioritization Coverage
- **Hypothesis:** Ranking 3D connected disputed components by expected error mass (`volume × mean_disagreement`) or `sure_then_big` (`judging.py`) concentrates the majority of true 3D error voxels into the top 3–5 clickable regions with high precision, dramatically outperforming random disputed regions or naive slice scanning.
- **Data:** 5 labelled Cryo-ET vesicle volumes (`CryoET008, 020, 024, 030, 042`, 8 masks each) and 2 labelled Placenta volumes (`WL011, WL019`, 10 masks each) against `sample_groundtruth/`.
- **Orders:** `random`, `biggest`, `sure_then_big` (`strong > 0.75`, then size), `expected_error` (`size * strong`).
- **Metrics:** Precision@K (share of voxels in top-K regions that are genuinely wrong vs GT) and Error Capture@K (share of all capturable disputed error voxels covered by top-K regions) for K = 1, 3, 5, 10, both for all masks and specifically for the judge's top-1 mask (the mask a user actually reviews).
- **Success bar:** Top-5 regions capture ≥50% of capturable disputed error voxels with ≥70% precision on vesicles; report honest placenta numbers alongside.

## Test 5: Scene Overview After Accept (Human-in-the-loop alternative to blind scene auto-accept)
_Added 2026-12-16 before running `test_overview.py`, requested by the UI thread so nobody accepts unseen masks._
- **Mechanism:** Keep `worst-first` as the queue order (not largest-scene-first). Whenever the person accepts an image in full review and ≥1 other waiting image shares the same scene (`ALIKE = 0.85`), show those waiting same-scene images side-by-side with their masks, all pre-ticked; the person unticks any wrong ones and confirms with one press.
  - Person catches a truly bad mask in the overview with probability `p_catch ∈ {0.50, 0.70, 0.90}`, and mistakenly unticks a truly good mask with probability `0.05`.
  - Ticked masks are accepted (and do not feed `cut_of`, which uses only full reviews). Unticked masks stay in the waiting queue for full review and are never pre-ticked in an overview again.
- **Data:** Lamella 132 dev images (42 scenes), 3 given models alone and 8 own models alone, under `random` and `series_burst` arrivals, 1 full review per 4 arrivals, 10% full-review error, 100 scene-bootstrapped draws.
- **Compared with:** `worst` alone and `canary_1_floor`.
- **Reported:** avg live waiting queue (`avg_q`), full reviews needed (`full_rev`), looks at an overview (`overviews`), bad among accepted (`bad_acc`, with 95% CI), and bad-mask wait time (`bad_wait`).
- **Success bar:** At `p_catch = 0.70`, cuts `full_rev` or `avg_q` vs `worst` (95% CI off 0 on at least one), keeps `bad_acc ≤ 10%` on the 3 given models (or clearly below `worst`'s 12%), and keeps `bad_wait` within +3 pp of `worst`.
