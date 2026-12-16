# Night 2 Pre-Registered, Self-Auditing Experiment Suite (`shared/night2/`)

_2026-12-16, Yoel with Gemini. Plan & Opus Anti-Sabotage Operator Contract: [`docs/notes/2026-12-16-overnight-plan-night-2.md`](../../docs/notes/2026-12-16-overnight-plan-night-2.md)._

**Mission:** Deliver a **100% Zero-Neural-Net Shipped Judge** (zero ONNX weights, zero GT anywhere in train or test, 100% interpretable microscopy physics + statistical consensus) **PLUS** a **GPU-verified Closed-Loop Active Retraining Proof** showing our zero-NN QC tool measurably improves real downstream segmentation models.

Every script below imports `guards.py` (hard anti-leakage + training sanity assertions) and writes an immutable SHA-256 receipt verified by `audit_night2.py` so an overnight Opus runner cannot silently shrink models, drop paired arms, cut epochs, or log broken runs as negative results.

## Pre-Built Scripts (Run Verbatim — Do Not Modify Hyperparameters)

| Script | Hardware | Objective |
|---|---|---|
| `guards.py` | — | Hard anti-leakage (`0` holdout, `0` seq leak, `0` labelled 3D in train/tune), `assert_training_healthy`, `cluster_bootstrap_ci`, SHA-256 `stamp_result`. |
| `audit_night2.py` | CPU (5s) | Verifies every `shared/night2/receipt_*.json` for SHA-256 integrity, `smoke=False`, locked minimum params, and `all_passed=True`. |
| `closed_loop_lamella.py` | **GPU #1** (24G, ~2.5h) | **Objective 4A:** Closed-loop active retraining on Lamella (5 folds × 3 seeds × `K ∈ {3,5,10}` × 6 paired strategies driven 100% by zero-NN `judge_v6`, incl. app-native `mc_diverse_patch` quick-fixes & `oracle`). |
| `closed_loop_synapsenet.py` | **GPU #1** (24G, ~2h) | **Objective 4B:** Closed-loop active retraining on 3D Cryo-ET SynapseNet **real labels** (3 seeds × `K ∈ {3,5}` × 4 paired strategies, `0.75 BCE + 0.25 Dice`, 18 untouched `sealed` real-GT vols). |
| `judge100_own_audit.py` | **GPU** (16G, ~15m) | **Track 0.4:** Fred's overfitting audit — tests supervised `judge100` vs zero-NN `judge_v6 @ 113ece8b` on our 8 own lamella models (zero `model_1..3` in pool). |
| `zero_nn_3d.py` | **CPU #1** (48G, ~1.5h) | **Tracks Z1 & Z2:** Closes 3–5m Placenta gap (`0.33/0.53 → >= 0.85` weightlessly via `fit_self^4 >= 1/3` + volume-native unsupervised GMM) + 1–2m Placenta & Vesicles (Glynn et al. `PMC12296509` `ConvexHull` sphericity, 3D EDT bilayer thickness, XY diameter, merged solidity, positive Z-cont, dark-shell contrast). |
| `error_maps_zero_nn.py` | **CPU #1** (32G, ~1.5h) | **Track E (`EM-1`, `EM-3`, `EM-4`):** Placenta asymmetric bite-aware posterior, Lamella 1-mask 3-tier physics+edge map (zero-NN replacement for `lam_l_s0.onnx`), and Lamella 3-mask shared-mistake map — all scored by 6-metric `eval_errormaps.py`. |
| `vesicle_e22_zero_nn.py` | **CPU #1** (48G, ~1.5h) | **Track Z3:** Zero-NN physics-gated E22 own-model vesicle Accept rescue across given (`sealed`/`labelled`), 11 own models, and SynapseNet real GT (fair LOO bad line). |
| `prioritization_v6.py` | **CPU** (32G, ~1h) | **Objective 5:** Submodular diverse worst-Z-slice 3D prioritization, cost-aware `EVI-per-Second` Expert-Time Simulator on `113ece8b`, and `judge_general` automatic one-sided skewness guard. |

## Verbatim Workstation Launch Commands

```bash
# Rung 0 — GPU Priority #1 (launch immediately!)
shared/overnight/launch -n n2-j100-audit -m 32 -t 1 -g 16 -- uv run shared/night2/judge100_own_audit.py
shared/overnight/launch -n n2-cl-lam     -m 32 -t 3 -g 24 -- uv run shared/night2/closed_loop_lamella.py
shared/overnight/launch -n n2-cl-syn     -m 32 -t 3 -g 24 -- uv run shared/night2/closed_loop_synapsenet.py

# Rung 0/1 — CPU Priority #1 (run in parallel with GPU!)
shared/overnight/launch -n n2-v6-own   -m 64 -t 3 -- bash -c 'uv run workspaces/yoel/judge-v6/own_models.py run lamella 12 && uv run workspaces/yoel/judge-v6/own_models.py run vesicle 8 && uv run workspaces/yoel/judge-v6/own_models.py run placenta 4 && uv run workspaces/yoel/judge-v6/own_models.py report'
shared/overnight/launch -n n2-em0      -m 32 -t 1 -- uv run workspaces/yoel/judge-audit/eval_errormaps.py --judge workspaces/yoel/judge-audit/judge_v6.py:judge_v6_no_models --tasks lamella,vesicle,placenta --lam-split look --3d-split sealed
shared/overnight/launch -n n2-z3d      -m 48 -t 2 -- uv run shared/night2/zero_nn_3d.py
shared/overnight/launch -n n2-em-zero  -m 32 -t 2 -- uv run shared/night2/error_maps_zero_nn.py
shared/overnight/launch -n n2-e22-zero -m 48 -t 2 -- uv run shared/night2/vesicle_e22_zero_nn.py
shared/overnight/launch -n n2-prio-gen -m 32 -t 2 -- uv run shared/night2/prioritization_v6.py

# Mandatory audit before EVERY push to main
uv run shared/night2/audit_night2.py
```
