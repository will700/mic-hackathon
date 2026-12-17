# Locked lamella holdout evaluation — Judge v7

_2026-12-17, 11:21 UTC, Will (with Gemini). Source: `shared/night2/eval_holdout_locked.py` → `shared/night2/out_holdout_locked.json`, run once on commit `ae47110` (`mask_inbox.judge.v7:judge`) after all four teammates agreed to evaluate Judge v7 alone. Status: final, locked (no judge changes permitted afterwards)._

On the 37 locked lamella holdout images (15 milling sequences), the shipped weightless Judge v7 (`mask_inbox.judge.v7:judge`) puts the proofread mask first in **67.6% of images (25/37)** and **64.6% per sequence (95% CI 42.6%–85.2%)**, and accepts **70.3% (26/37)** of 3-mask model-only cases in balanced mode with **3.8% (1/26)** above the 0.4% error line (and **0/26** above 1.0%).

## Results (`v7_app` = `mask_inbox.judge.v7:judge`)

Candidate slots were shuffled per image (`seed = image_num * 7919 + 13`), ignoring slot letters and filenames.

### 4-mask ranking (3 model masks + 1 proofread mask; luck = 25%)

| Slice | Images | Sequences | Proofread first (per image) | Proofread first (per sequence, 95% cluster-bootstrap CI) |
|---|---:|---:|---:|---:|
| **All holdout** | 37 | 15 | **25/37 (67.6%)** | **64.6%** (42.6%–85.2%) |
| 8-bit | 28 | 14 | 17/28 (60.7%) | 62.9% (39.3%–84.3%) |
| 16-bit | 9 | 1 | 8/9 (88.9%) | 88.9% (1 sequence only) |

- **Mean wrong pixels of top-1 pick (4-mask):** **0.118%** (95% CI 0.045%–0.204%).
- **Runtime (4-mask + 3-mask combined):** **0.47 s/image** (CPU, `numpy` + `scipy` only).

### 3-mask model-only ranking & triage verdicts

- **Extra wrong pixels vs oracle best of the 3 models:** **0.044 pp** (95% CI 0.010–0.087 pp).

| Mode | Accepted | Bad among accepted (≥0.4% err) | Bad among accepted (≥1.0% err) | Review | Rejected | Truly bad among rejected (≥0.4% err) |
|---|---:|---:|---:|---:|---:|---:|
| Cautious | 19/37 (51.4%) | 0/19 (0.0%) | 0/19 (0.0%) | 12 | 6 | 1/6 (16.7%) |
| **Balanced** | **26/37 (70.3%)** | **1/26 (3.8%)** | **0/26 (0.0%)** | **5** | **6** | **1/6 (16.7%)** |
| Lenient | 28/37 (75.7%) | 2/28 (7.1%) | 0/28 (0.0%) | 3 | 6 | 1/6 (16.7%) |

## Caveats to state alongside these numbers

- **Pre-split exposure:** Three early exploratory analyses scored all 169 images against `key.csv` before the dev/holdout split existed (`shared/splits/README.md`); nothing was fitted to the key in any of them.
- **The held-back images do not show that later versions got better (added 17 Dec, Yoel with Claude).** The first simple brightness-and-contrast check, run on all 169 images before the split, implies about 32 of these 37 right (`2026-12-15-findings-audit.md`, finding 2); v7 gets 25. The 32 is worked out from two percentages, not from a run on these images, and 37 images from 15 sequences are few. So use this result for "well above luck (25%), even at the low end of the range", and not for "our improvements carry over". `[?]` Will: do you read it the same way?
- **Small sample / wide CI:** The holdout has 15 milling sequences (only 1 sequence for 16-bit, 9 frames). Report the cluster-bootstrap CI (`42.6%–85.2%`) alongside the point estimate.
- **Reject precision on holdout:** Only 1 of the 6 rejected 3-mask holdout images exceeded 0.4% wrong pixels (unlike dev's 88.9% truly bad among rejects): the other 5 had high inter-model disagreement despite the top-ranked model being <0.4% wrong.
- **No tuning after this run:** Judge v7 is frozen as shipped; do not modify thresholds or rules based on this output.
