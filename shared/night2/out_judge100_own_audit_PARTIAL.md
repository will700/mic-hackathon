# Track 0.4: Fred's Overfitting Audit — `judge100` vs Zero-NN `judge_v6` on 8 Own Lamella Models (Zero `model_1..3`)

**PARTIAL: 291 of 396 pre-registered draws (131 images), in random order within shards; not the pre-registered result and no receipt.**

Computed by `judge100_own_audit_sharded.py` (same draws and metrics as `judge100_own_audit.py`, split over CPU shards; deviation 5). Draws: `291` | Sequences: `42` | Smoke: `False`

| Task (Unseen Own-Model Pools) | Zero-NN `judge_v6 @ 113ece8b` | Supervised `judge100` | `judge100 - v6` (95% seq CI) |
|---|---:|---:|---|
| **4-mask proofread Top-1 (per seq)** | 78.7% | 71.1% | -7.7 pp (-16.2 to +0.8) |
| **3-mask lab pool: pixels lost (%)** (lower=better; random 1.997%) | 0.991% | 0.217% | -0.774 pp (-1.477 to -0.202) |

Per draw (not per sequence): corrected first v6 73.9%, judge100 64.9%.

