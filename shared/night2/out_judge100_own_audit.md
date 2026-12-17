# Track 0.4: Fred's Overfitting Audit — `judge100` vs Zero-NN `judge_v6` on 8 Own Lamella Models (Zero `model_1..3`)

Computed by `judge100_own_audit_sharded.py` (same draws and metrics as `judge100_own_audit.py`, split over CPU shards; deviation 5). Draws: `396` | Sequences: `42` | Smoke: `False`

| Task (Unseen Own-Model Pools) | Zero-NN `judge_v6 @ 113ece8b` | Supervised `judge100` | `judge100 - v6` (95% seq CI) |
|---|---:|---:|---|
| **4-mask proofread Top-1 (per seq)** | 78.8% | 73.2% | -5.6 pp (-13.0 to +1.9) |
| **3-mask lab pool: pixels lost (%)** (lower=better; random 2.147%) | 1.400% | 0.219% | -1.180 pp (-2.028 to -0.429) |

Per draw (not per sequence): corrected first v6 73.5%, judge100 66.9%.

