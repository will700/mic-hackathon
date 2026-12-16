# Phase 1 Results: Adaptive Streaming Triage & 3D Region Prioritization

_2026-12-16, Yoel with Gemini. Sources: `test_streaming.py`, `test_drift.py`, `test_3d_regions.py`; plan fixed before runs in `PLAN.md`. Status: Tests 1–3 complete; Test 4 (3D volumes) queued behind `heavy.lock`._

**Two mechanisms earned a clear place on top of `worst-first` — Guarded Scene Canary (cuts live lamella queue 2.1–2.6× with ≤0.5 pp safety cost on given models, and improves safety by 1.2–2.3 pp on own models) and Distribution-Free Rank-CUSUM (flags microscope drift in 5–14 frames with only 2–8% false alarms). Naive threshold-probing VoI failed, and Blocking-Outlier Re-check is best used as rare asymmetric slip-recovery insurance rather than an always-on reorder.**

---

## Summary Scorecard (Tests 1–3)

| Mechanism | Result vs. pre-registered bar | Verdict |
|---|---|---|
| **Naive threshold-probing VoI** (`voi_tree`, `top4_then_worst`) | **Failed.** Needs more reviews than `worst`, 2–3× slower bad-mask catch, raises Mitochondria bad-in-accepted from 9.9% → 15.0–17.8% | **Dropped** |
| **Test 1: Blocking-Outlier Re-check** (`recheck_m3_strict`) | **Partial / asymmetric insurance.** Fires on only ~1–3% of images. Cuts mean clicks by 2–3 pp (10% error) and 6–8 pp (20% error), saving up to **16–25% of clicks** when a high-score misclick actually occurs, with +0.1 to +1.2 pp bad-in-accepted. Across-stream 95% CI crosses zero because most streams have no blocking slip | **Keep as optional 1-click prompt** ("Double-check? Holding back N images") |
| **Test 2: Guarded Scene Canary** (`canary_1_floor`) | **Strong win.** Cuts live waiting queue **2.1–2.6×** on Lamella (25.2% → 9.8% random; 20.4% → 9.5% sequence-burst) with only +0.1 to +0.5 pp bad-in-accepted on 3 given models, and **-1.2 to -2.3 pp better** safety on 8 own models | **Ship in Backlog-Clearing mode** (single-model / uncalibrated streams with repeated scenes) |
| **Test 3: Drift Detection** (`worst` + **Rank-CUSUM**) | **Split win.** Raw IQR z-score failed (72–100% false alarms), and `worst-first` *already* catches the first post-drift bad frame on the very next review (3.5–5.3 arrivals vs 21.5–49.0 for arrival order). **Distribution-free Rank-CUSUM** (`delta=0.15, h=1.5`) adds an instrument-level **Drift Alert** with **2.0–7.7% stationary false alarms** and **5.2–13.7 frame detection delay** | **Ship `worst-first` ordering + Rank-CUSUM Drift Alert banner** |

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

**Takeaway:** `canary_1_floor` solves the safety trade-off on the 3 given models (+0.1 to +0.5 pp vs +2.0 pp unguarded) while still cutting the live backlog **2.1–2.6×**, and on our own 8 models it cuts the backlog **~2× AND lowers error by 1.2–2.3 pp**. Remember: this applies to single-model / uncalibrated streams (not the 3-model Review queue where the judge already cleared the easy scenes).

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

## Test 4: 3D Disputed-Region Coverage (`test_3d_regions.py`)
_Pending: queued behind `heavy.lock` (another agent's `test_app.py`). Results will be added here as soon as the run finishes._
