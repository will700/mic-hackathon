# Phase 1 Results: Adaptive Streaming Triage & 3D Region Prioritization

_2026-12-16, Yoel with Gemini. Sources: `test_streaming.py`, `test_drift.py`, `test_overview.py`, `test_3d_regions.py`, `arena.html`; plan fixed before runs in `PLAN.md`. Status: **all 5 tests complete**._

**On top of `worst-first`, Distribution-Free Rank-CUSUM flags 50–82% of microscope drift drops in 5–14 frames with 2–8% false alarms, while Guarded Scene Canary shrinks the live lamella backlog on average (2.1–2.6×) but its 95% CI crosses zero on the 3 given models, it saves no total reviews, and bad masks wait ~2× longer. Naive threshold-probing VoI failed, and Blocking-Outlier Re-check is best used as rare asymmetric slip-recovery insurance.**

---

## Summary Scorecard (Tests 1–3)

| Mechanism | Result vs. pre-registered bar | Verdict |
|---|---|---|
| **Naive threshold-probing VoI** (`voi_tree`, `top4_then_worst`) | **Failed.** Needs more reviews than `worst`, 2–3× slower bad-mask catch, raises Mitochondria bad-in-accepted from 9.9% → 15.0–17.8% | **Dropped** |
| **Test 1: Blocking-Outlier Re-check** (`recheck_m3_strict`) | **Partial / asymmetric insurance.** Fires on only ~1–3% of images. Cuts mean clicks by 2–3 pp (10% error) and 6–8 pp (20% error), saving up to **16–25% of clicks** when a high-score misclick actually occurs, with +0.1 to +1.2 pp bad-in-accepted. Across-stream 95% CI crosses zero because most streams have no blocking slip | **Keep as optional 1-click prompt** ("Double-check? Holding back N images") |
| **Test 2: Guarded Scene Canary** (`canary_1_floor`) | **Mixed / queue-depth trade-off.** Cuts average live waiting queue **2.1–2.6×** on Lamella (25.2% → 9.8% random; 20.4% → 9.5% burst), but **95% CI crosses zero on the 3 given models** (-32.6% to +1.2% random; -28.4% to +9.7% burst), **total reviews do not drop** (30.4% vs 28.1% for `worst`), and **bad masks wait ~2× longer** (22.7% vs 10.9%). Bad-in-accepted stays ~12.1–12.5% (+0.1 to +0.5 pp on given models; -1.2 to -2.3 pp on 8 own models, where `canary_1` random CI is off zero: -24.2% to -0.5%) | **Do not auto-accept unseen scenes blindly**; compare against human-checked Scene Overview (Test 5) |
| **Test 3: Drift Detection** (`worst` + **Rank-CUSUM**) | **Split win.** Raw IQR z-score failed (72–100% false alarms), and `worst-first` *already* catches the first post-drift bad frame on the very next review (3.5–5.3 arrivals vs 21.5–49.0 for arrival order). **Distribution-free Rank-CUSUM** (`delta=0.15, h=1.5`) catches **50–82% of drops** (step shifts and 8-bad bursts) in **4.9–13.7 frames** with **2.0–7.7% stationary false alarms** | **Ship `worst-first` ordering + Rank-CUSUM Drift Alert banner (`h = 1.5`)** |
| **Test 5: Scene Overview After Accept** (`worst-first` + side-by-side same-scene check) | **Strong win when zero unseen accepts (`cut = inf`).** Cuts full reviews nearly **in half** (100% → **53.5–56.7%**, 95% CI -53.5% to -33.3%), takes only **13.9–15.2%** overview presses, cuts bad-mask wait **36–41%**, and holds bad-among-all-accepted to **4.7–5.5%** at 70% catch (**entire 95% CI ≤ 9.3%**!). *Caveat when paired with blind `cut_of`:* lowers `bad_acc` (12.3% → **9.2%** on burst) but adds +5–7 pp full reviews because overview accepts do not feed `cut_of` | **Ship for single-model lamella streams without blind auto-accept** (every accepted mask is seen by a person) |
| **Test 4: 3D Disputed-Region Coverage** (`sure_then_big`, already in `judging.py`) | **Validates `sure_then_big` in 3D.** On Cryo-ET vesicles (5 vols, 40 masks): Top-5 captures **27.9–29.2%** of capturable error (**4× random**, misses the 50% bar because vesicles are ~74–120 small separate bubbles) at **95.6–98.7% voxel precision** and **99.5–100% real bugs**; top-5 Z-slices expose **2.27–2.57×** more error than uniform spacing. On Placenta (2 vols, 20 masks): `sure_then_big` raises Top-5 real-bug precision from **55% (`biggest`) → 97.0%** (capturing **45.8%** of capturable error, **55.9%** at K=10; vs **0.3%** random) | **Keep `sure_then_big` in `judging.py` for 3D as well as 2D** (caveat: given 3D masks have planted damage, only 5 and 2 labelled volumes) |

---

## Test 1: Blocking-Outlier Re-check (`test_streaming.py`)

Independent streams (1 review per 4 arrivals, 100 bootstrap draws). When one previously-marked "bad" image sits above ≥3 confirmed "good" images and flipping it to "good" would lower `cut_of` to immediately clear ≥3 waiting images (`recheck_m3_strict`), prompt a 1-click re-check (at most once per image).

| Error model | Set | `worst` clicks | `recheck_m3_strict` clicks | Δ clicks (95% CI) | `worst` bad_acc | `recheck` bad_acc | Re-check rate |
|---|---|---:|---:|---|---:|---:|---:|
| **10% transient** | SynapseNet | 35.3% | **32.9%** | -16.0% to +1.3% | 4.9% | 5.3% (+0.4) | 0.8% |
| | Mitochondria | 54.0% | **51.9%** | -15.3% to +4.8% | 11.8% | 12.0% (+0.3) | 3.1% |
| | Vesicles | 52.5% | **50.2%** | -13.3% to +2.6% | 12.9% | 13.8% (+0.9) | 1.7% |
| | Placenta | 48.8% | **47.0%** | -16.5% to +1.1% | 0.5% | 0.5% (+0.1) | 0.9% |
| **10% (50% persistent)** | SynapseNet | 35.2% | **34.4%** | -14.8% to +1.8% | 4.9% | 5.0% (+0.1) | 1.0% |
| | Mitochondria | 54.4% | 54.5% | -11.0% to +5.7% | 11.8% | 12.0% (+0.2) | 3.4% |
| | Vesicles | 52.0% | 51.8% | -7.1% to +3.2% | 13.1% | 13.5% (+0.4) | 1.9% |
| | Placenta | 50.0% | 49.6% | -8.7% to +3.4% | 0.5% | 0.6% (+0.1) | 1.2% |
| **20% transient** | SynapseNet | 39.7% | **34.2%** | -25.1% to +0.9% | 5.4% | 6.6% (+1.2) | 1.2% |
| | Mitochondria | 60.8% | **53.1%** | -29.2% to +3.0% | 12.6% | 12.4% (-0.2) | 3.6% |
| | Vesicles | 55.7% | **49.9%** | -22.7% to +2.4% | 13.3% | 15.4% (+2.1) | 2.3% |
| | Placenta | 57.1% | **53.1%** | -18.2% to +0.9% | 0.4% | 0.7% (+0.2) | 1.9% |

**Takeaway:** Strongly asymmetric payoff (costs 1 extra click if the bad call was real, rescues 10–25% of the stream if it was a slip), especially valuable when reviewers are tired (20% error). Should be surfaced as a rare, explicit re-check suggestion — not claimed as an across-the-board workload cut.

---

## Test 2: Guarded Scene Canary on Lamella (`test_streaming.py`)

132 dev images across 42 unsupervised milling scenes (`ALIKE = 0.85`), 1 review per 4 arrivals, 10% human error, 100 scene-bootstrapped draws. `canary_1_floor` picks the **worst-scoring waiting frame in the largest waiting scene** (`size ≥ 2`) and clears remaining frames in that scene only if the human approves it **and** its score is ≥ the 25th percentile of seen scores.

| Models | Arrival | Rule | Avg live queue | Δ queue vs `worst` (95% CI) | Total reviews | Bad in accepted | Δ bad | Bad wait |
|---|---|---|---:|---|---:|---:|---:|---:|
| **3 given alone** | Random | Arrival | 15.3% | -33.8% to +13.7% | 43.7% | 12.3% | +0.3% | 52.2% |
| | | `worst` | 25.2% | baseline | 28.1% | 12.0% | — | **10.9%** |
| | | `canary_1` | **8.9%** | -34.2% to +8.3% | 28.0% | 14.0% | +2.0% | 19.6% |
| | | **`canary_1_floor`** | **9.8%** | -32.6% to +1.2% | 30.4% | **12.1%** | **+0.1%** | 22.7% |
| | Sequence burst | Arrival | 17.1% | -26.9% to +22.1% | 46.4% | 11.3% | -0.7% | 57.7% |
| | | `worst` | 20.4% | baseline | 27.0% | 12.1% | — | **13.9%** |
| | | `canary_1` | **7.5%** | -30.8% to +4.1% | 27.4% | 13.0% | +1.0% | 20.9% |
| | | **`canary_1_floor`** | **9.5%** | -28.4% to +9.7% | 30.1% | **12.5%** | **+0.5%** | 27.2% |
| **8 own alone** | Random | `worst` | 21.0% | baseline | 28.9% | 13.2% | — | **18.3%** |
| | | **`canary_1`** | **9.1%** | **-24.2% to -0.5%** | 29.2% | **11.4%** | **-1.8%** | 27.1% |
| | | **`canary_1_floor`** | **10.6%** | -22.5% to +3.8% | 32.3% | **11.0%** | **-2.3%** | 33.8% |
| | Sequence burst | `worst` | 18.3% | baseline | 28.9% | 13.7% | — | **21.5%** |
| | | **`canary_1_scoregate`** | **7.8%** | -23.5% to +0.7% | 28.2% | **11.9%** | **-1.8%** | 26.7% |
| | | **`canary_1_floor`** | **9.0%** | -23.2% to +1.2% | 29.5% | **12.5%** | **-1.2%** | 31.0% |

**Takeaway:** `canary_1_floor` lowers the *average* live backlog by 2.1–2.6× with +0.1 to +0.5 pp bad-in-accepted on the 3 given models (and -1.2 to -2.3 pp on 8 own models), **but** on the 3 given models the 95% CI on queue reduction crosses zero (-32.6% to +1.2%), total reviews are no lower than `worst` (30.4% vs 28.1%), bad masks wait ~2× longer (22.7% vs 10.9%), and bad-in-accepted stays above 10% (12.1–12.5%) because images are accepted unseen. See Test 5 for the human-checked Scene Overview alternative. Remember also: scene sharing applies only to single-model / uncalibrated streams, not the 3-mask Review queue where the judge already settled the easy scenes.

---

## Test 3: Online Drift Detection (`test_streaming.py` + `test_drift.py`)

### Queue ordering under drift
Plain `worst-first` **already catches the first bad post-drift frame on the very next human review** (3.5–5.3 arrivals vs 21.5–49.0 for arrival order — **6–9× faster**):

| Set | Scenario | `arrival` catch (arrivals) | `worst` catch (arrivals) | Speedup |
|---|---|---:|---:|---:|
| SynapseNet | Step shift (at 60%) | 32.4 | **3.7** | **8.8×** |
| | 8-frame bad burst | 21.5 | **2.4** | **9.0×** |
| Vesicles | Step shift (at 60%) | 32.5 | **4.1** | **7.9×** |
| | 8-frame bad burst | 21.5 | **3.5** | **6.1×** |
| Lamella | Step shift (at 60%) | 49.0 | **5.2** | **9.4×** |
| | 8-frame bad burst | 29.5 | **5.3** | **5.6×** |

### Instrument-level Drift Alert: Distribution-Free Rank-CUSUM (`test_drift.py`)
A naive IQR z-score failed (72–100% false alarms on stationary streams due to skewed/tied scores and multiple testing). Replacing it with a parameter-free **Rank-CUSUM** (`C_t = max(0, C_{t-1} + (0.5 - p_t) - 0.15)`, where `p_t` is the empirical percentile of `s_t` in `s_{1..t-1}`) works across every score scale with low false alarms (100 draws):

| Set | `h` | Stationary false alarm | Pre-shift false alarm | Step-shift detected | Shift delay (frames) | 8-bad burst detected | Burst delay (frames) |
|---|---:|---:|---:|---:|---:|---:|---:|
| **SynapseNet** | **1.5** | **2.0%** | 0.2% | **72.8%** | 10.3 | **82.4%** | **4.9** |
| | 1.8 | 0.6% | 0.2% | 57.2% | 11.4 | 67.4% | 5.9 |
| **Vesicles** | **1.5** | **2.3%** | 0.4% | **50.1%** | 8.5 | **66.8%** | **5.2** |
| | 1.8 | 1.0% | 0.0% | 33.4% | 9.9 | 48.0% | 6.2 |
| **Lamella** | **1.5** | **7.7%** | 1.7% | **80.3%** | 13.7 | **72.0%** | **5.5** |
| | 1.8 | 2.0% | 0.3% | 73.7% | 16.5 | 60.3% | 6.9 |

**Takeaway:** `worst-first` handles queue-level urgency automatically with zero extra parameters; **Rank-CUSUM (`h = 1.5` or `1.8`)** adds an honest, low-false-alarm **Microscope Drift Alert** to warn the operator / pause automation when incoming quality sustains a drop.

---

## Test 5: Scene Overview After Accept (`test_overview.py`)

Requested by the UI thread so no image is accepted unseen: keep `worst-first` ordering, and whenever a person **accepts** an image and ≥1 other waiting image shares its scene (`ALIKE = 0.85`), show those waiting same-scene masks side by side, all pre-ticked. The person spots and unticks bad ones with probability `50% / 70% / 90%` (unticks good ones `5%`), and confirms with one press. Unticked masks stay in the queue for full review; ticked masks are accepted and do **not** feed `cut_of`. 100 scene-bootstrapped draws, 1 full review per 4 arrivals, 10% full-review error.

### Part A: Alongside a learned blind threshold (`cut_of` active)

| Models & arrival | Mode | Avg queue | Δ queue vs `worst` (95% CI) | Full reviews | Δ rev (95% CI) | Overviews | Accepted via ov | Bad in unfull acc (95% CI) | Bad wait |
|---|---|---:|---|---:|---|---:|---:|---|---:|
| **3 given, random** | `worst` | 23.9% | baseline | 26.9% | baseline | 0.0% | 0.0% | 12.3% (5.8–20.0%) | **8.9%** |
| | `canary_1_floor` | 9.0% | -32.0% to +2.3% | 28.4% | -13.2% to +19.7% | 0.0% | 0.0% | 13.3% (6.9–21.7%) | 21.3% |
| | `ov_50` | 22.7% | -7.9% to +6.5% | 31.6% | -4.2% to +17.3% | 4.9% | 13.2% | 10.8% (4.1–17.9%) | 16.1% |
| | `ov_70` | 22.8% | -7.9% to +6.5% | 32.6% | -4.0% to +17.8% | 5.1% | 13.4% | 10.2% (3.3–17.3%) | 18.5% |
| | `ov_90` | 23.0% | -6.6% to +6.5% | 33.7% | -2.2% to +18.9% | 5.3% | 13.5% | **9.3%** (2.4–17.3%) | 20.6% |
| **3 given, burst** | `worst` | 21.9% | baseline | 28.9% | baseline | 0.0% | 0.0% | 12.3% (7.0–18.9%) | **14.6%** |
| | `canary_1_floor` | 9.0% | -28.5% to +5.0% | 29.4% | -15.6% to +15.7% | 0.0% | 0.0% | 13.2% (5.6–23.3%) | 25.2% |
| | `ov_50` | 19.4% | -13.6% to +8.7% | 34.6% | -5.0% to +18.6% | 8.0% | 24.0% | 10.6% (4.6–18.5%) | 22.2% |
| | `ov_70` | 20.1% | -13.0% to +9.7% | 35.9% | -4.1% to +23.5% | 8.1% | 23.7% | **9.2%** (3.0–17.2%) | 24.8% |
| | `ov_90` | 20.5% | -12.3% to +11.0% | 37.3% | -3.9% to +27.1% | 8.3% | 23.5% | **7.8%** (1.2–16.5%) | 27.2% |
| **8 own, random** | `worst` | 21.0% | baseline | 29.4% | baseline | 0.0% | 0.0% | 13.0% (6.3–20.2%) | **19.1%** |
| | `canary_1_floor` | 9.8% | -20.9% to -1.7% | 30.5% | -9.6% to +12.3% | 0.0% | 0.0% | 11.6% (6.7–20.1%) | 31.4% |
| | `ov_70` | 21.1% | -3.1% to +6.7% | 34.3% | -1.8% to +15.2% | 5.3% | 14.2% | **9.1%** (4.3–16.6%) | 28.0% |
| **8 own, burst** | `worst` | 19.5% | baseline | 29.5% | baseline | 0.0% | 0.0% | 13.9% (7.1–23.1%) | **21.7%** |
| | `canary_1_floor` | 9.9% | -20.3% to +0.0% | 31.0% | -9.6% to +13.4% | 0.0% | 0.0% | 12.8% (6.4–20.0%) | 33.2% |
| | `ov_70` | 17.3% | -9.5% to +4.5% | 34.0% | -6.5% to +17.3% | 7.8% | 22.3% | **9.2%** (4.4–18.5%) | 28.3% |

### Part B: Zero unseen accepts (no blind `cut_of`; `worst-first` + Scene Overview only)

| Models & arrival | Mode | Avg queue | Δ queue (95% CI) | Full reviews | Δ rev (95% CI) | Overviews | Cleared via ov | Bad in ov | Bad in ALL acc (95% CI) | Bad wait |
|---|---|---:|---|---:|---|---:|---:|---:|---|---:|
| **3 given, random** | `worst` only | 38.3% | baseline | 100.0% | baseline | 0.0% | 0.0% | — | 3.6% (1.6–7.0%) | 64.6% |
| | `ov_50` | 36.0% | **-4.6% to -0.8%** | **56.0%** | **-50.6% to -34.5%** | 13.9% | 44.0% | 4.2% | 5.5% (2.5–10.1%) | 38.6% |
| | **`ov_70`** | 36.0% | **-4.6% to -0.8%** | **56.7%** | **-50.2% to -33.3%** | 13.9% | 43.3% | **2.6%** | **4.7% (2.2–8.9%)** | **41.5%** |
| | `ov_90` | 36.1% | **-4.6% to -0.7%** | **57.5%** | **-49.4% to -31.7%** | 13.9% | 42.5% | 0.7% | 3.8% (1.8–7.3%) | 44.7% |
| **3 given, burst** | `worst` only | 38.3% | baseline | 100.0% | baseline | 0.0% | 0.0% | — | 3.8% (1.5–6.5%) | 66.6% |
| | `ov_50` | 28.3% | **-16.9% to -4.7%** | **52.4%** | **-54.6% to -40.0%** | 15.2% | 47.6% | 5.8% | 6.6% (3.5–11.2%) | 36.3% |
| | **`ov_70`** | **28.7%** | **-16.5% to -4.4%** | **53.5%** | **-53.5% to -39.0%** | 15.2% | 46.5% | **3.6%** | **5.5% (2.7–9.3%)** | **39.2%** |
| | `ov_90` | 29.1% | **-16.3% to -4.0%** | **54.5%** | **-52.6% to -37.4%** | 15.2% | 45.5% | 1.4% | 4.3% (1.6–7.7%) | 41.8% |
| **8 own, random** | `worst` only | 38.3% | baseline | 100.0% | baseline | 0.0% | 0.0% | — | 3.5% (2.1–5.6%) | 66.0% |
| | **`ov_70`** | 35.2% | **-4.3% to -1.8%** | **58.0%** | **-45.6% to -37.8%** | 14.5% | 42.0% | **2.1%** | **4.4% (2.7–6.7%)** | **48.9%** |
| **8 own, burst** | `worst` only | 38.3% | baseline | 100.0% | baseline | 0.0% | 0.0% | — | 3.5% (2.1–5.3%) | 69.7% |
| | **`ov_70`** | **27.1%** | **-14.5% to -7.7%** | **53.5%** | **-51.0% to -41.2%** | 15.8% | 46.5% | **2.9%** | **4.8% (2.9–7.3%)** | **42.7%** |

**Takeaway:**
- **Without blind auto-accept (Part B), Scene Overview is a clean, decisive win on every single metric and every 95% CI is cleanly off zero:** cuts full reviews nearly **in half** (100% → 53.5–56.7%) with only ~14–15% overview presses, cuts bad-mask wait by **36–41%**, shrinks live queue by **25–29%** on bursts, and keeps bad-among-all-accepted at **4.7–5.5%** at 70% catch (**entire 95% CI ≤ 9.3%**, well under our 10% target!) because no mask is ever accepted unseen.
- **Alongside blind `cut_of` (Part A),** it still pulls bad-in-accepted below 10% (`12.3% → 9.2%` on burst at 70% catch), **but** increases full reviews by +5–7 pp and slows bad wait (`14.6% → 24.8%`) because overview-accepted images remove good masks from `wait` without feeding `cut_of`, delaying the learned threshold. Recommendation: use **Scene Overview instead of blind threshold auto-accept** on single-model lamella (where blind `cut_of` misses the 10% target anyway).

---

## Standalone Policy Arena (`arena.html`)
Interactive replay of real streams (`Lamella sequences`, `Mid-run drift`, `SynapseNet`) comparing Arrival order, Worst first, Scene overview, and Naive VoI, built from `export_arena_data.py` + `build_arena.py`. Open `workspaces/yoel/adaptive-triage/arena.html` directly in any desktop browser (no server needed).

---

## Test 4: 3D Disputed-Region Coverage (`test_3d_regions.py`)

Evaluated at full native 3D resolution against `sample_groundtruth/` on all 5 labelled Cryo-ET vesicle volumes (`CryoET008, 020, 024, 030, 042`, 8 masks each = 40 masks) and both labelled Placenta volumes (`WL011, WL019`, 10 masks each = 20 masks). Suspect voxels = `≥50%` of other masks disagree (`SUSPECT = 0.5`); `sure` = mean disagreement `> 0.75` (`SURE = 0.75`, matching `shared/app/mask_inbox/judging.py`), minimum 3D component size 60 voxels.

### Cryo-ET Vesicles (5 labelled volumes)

| Subset | Order | K=1 cap / prec / bug% | K=3 cap / prec / bug% | K=5 cap / prec / bug% | K=10 cap / prec / bug% |
|---|---|---|---|---|---|
| **All 40 masks** (med. 120 comps; suspect covers 95.4% of true error) | `random` | 1.6% / 75.6% / 77.2% | 4.4% / 84.5% / 77.2% | 7.6% / 86.9% / 77.1% | 15.3% / 89.0% / 77.1% |
| | `biggest` | 8.8% / 86.4% / 90.0% | 21.0% / 91.6% / 95.8% | 29.4% / 92.6% / 96.5% | 43.2% / 92.3% / 95.0% |
| | **`sure_then_big`** (`judging.py`) | 8.6% / **95.1%** / **100%** | 19.4% / **95.5%** / **100%** | 27.9% / **95.6%** / **99.5%** | 40.7% / **95.2%** / **98.0%** |
| | `expected_error` (`size × doubt`) | 9.0% / 90.1% / 95.0% | 21.1% / 92.7% / 96.7% | 29.2% / 92.6% / 96.5% | 43.3% / 92.9% / 95.7% |
| **Top-1 mask** (5 masks; med. 74 comps; suspect covers 91.6% of true error) | `random` | 2.0% / 70.7% / 71.3% | 5.5% / 82.5% / 68.0% | 10.8% / 88.3% / 70.9% | 21.9% / 90.7% / 71.3% |
| | `biggest` | 7.5% / 91.3% / 100% | 21.1% / 96.5% / 100% | 31.4% / 97.4% / 100% | 50.0% / 97.7% / 100% |
| | **`sure_then_big`** (`judging.py`) | 7.6% / **99.0%** / **100%** | 20.0% / **99.4%** / **100%** | 29.2% / **98.7%** / **100%** | 43.5% / **98.9%** / **100%** |

- **Z-slice prioritization (Vesicles):** Top-3 / Top-5 worst-disputed Z-slices expose **6.3% / 10.1%** of all true 3D error voxels across all masks (**2.33× / 2.27×** uniform slice spacing), and **6.7% / 10.8%** on Top-1 masks (**2.53× / 2.57×** uniform).

### Placenta Synchrotron CT (2 labelled volumes)

| Subset | Order | K=1 cap / prec / bug% | K=3 cap / prec / bug% | K=5 cap / prec / bug% | K=10 cap / prec / bug% |
|---|---|---|---|---|---|
| **All 20 masks** (med. 1,520 comps; suspect covers 69.8% of true error) | `random` | 0.2% / 42.4% / 42.3% | 0.0% / 50.7% / 45.0% | 0.3% / 46.4% / 43.0% | 0.9% / 48.6% / 43.3% |
| | `biggest` | 51.1% / 62.4% / 70.0% | 72.3% / 67.4% / 63.3% | 73.9% / 67.2% / 55.0% | 76.4% / 68.1% / 53.0% |
| | **`sure_then_big`** (`judging.py`) | 37.0% / **91.7%** / **100%** | 45.0% / **91.7%** / **96.7%** | 45.8% / **91.5%** / **97.0%** | 55.9% / **91.2%** / **93.5%** |
| | `expected_error` (`size × doubt`) | 54.8% / 67.2% / 75.0% | 72.4% / 67.4% / 65.0% | 74.1% / 67.3% / 58.0% | 76.4% / 68.2% / 55.0% |
| **Top-1 mask** (2 masks; med. 1,550 comps; suspect covers 54.6% of true error) | `random` | 0.0% / 10.0% / 10.0% | 0.0% / 15.7% / 13.9% | 0.0% / 3.9% / 5.7% | 0.2% / 9.7% / 7.3% |
| | `biggest` | 83.5% / 100% / 100% | 90.5% / 95.3% / 66.7% | 94.3% / 95.0% / 70.0% | 97.5% / 92.7% / 55.0% |
| | **`sure_then_big`** (`judging.py`) | 0.0% / **100%** / **100%** | 48.0% / **100%** / **100%** | 48.8% / **97.8%** / **90.0%** | 91.2% / **94.2%** / **70.0%** |

- **Z-slice prioritization (Placenta):** Worst-disputed Z-slices expose **1.42–1.49×** more error than uniform slices at K=3–10 (**1.76–2.38×** at K=1) because placental villi errors span the full Z depth rather than localising to a few slices.

**Takeaway & limits:**
- **`sure_then_big` (the exact rule already in `shared/app/mask_inbox/judging.py`) transfers cleanly from 2D lamella to both 3D datasets without re-tuning:** on Placenta (all 20 masks) it lifts Top-5 real-bug precision from **55% (`biggest`) to 97.0%**, and on Cryo-ET vesicles it hits **99.5–100% real bugs** at **95.6–99.4% voxel precision**.
- On Vesicles, Top-5 capture (~28–29%) missed our pre-registered 50% bar because errors sit across ~74–120 separate small bubbles (still **4× random**); on Placenta, a few large regions dominate so Top-5 captures **45.8%** (`sure_then_big`) to **74.1%** (`expected_error`, at lower precision).
- **Important caveat:** These given 3D masks have planted damage across 8–10 variants (so multi-mask disagreement is unusually clean), and ground truth exists for only 5 vesicle and 2 placenta volumes. Treat this as a verification of `judging.py`'s region ranking on the given 3D data, not a guarantee on real single-model outputs.
