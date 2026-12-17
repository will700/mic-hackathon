# Night 2: Continuous Compute Backlog (08:30 UK Report Checkpoint, Keep Running Until 11:00 UK)

_Updated 2026-12-17 04:20 UK (Will: "08:30 wrap up of progress is important, but can keep running until 11 afterwards doing extra stuff")._

Keep the RTX PRO 6000 GPU and CPU continuously utilized on the high-value queue below. **At 08:00–08:30 UK**, push a clean Morning Report checkpoint (`audit_night2.py`, regenerated figures, updated brief) for the 09:00 team meeting — **then keep running remaining backlog items until 11:00 UK**.

**Hard guardrails (always):**
- NEVER edit any pre-built `shared/night2/*.py` whose SHA-256 is verified by `audit_night2.py`.
- NEVER open the 37 locked lamella holdout images (`shared/splits/lamella_split.json`).
- NEVER edit `shared/app/` or teammates' workspaces (`workspaces/yoel/`, `workspaces/fred/`, `workspaces/giorgia/`).
- NEVER launch teammate requests (`shared/compute/requests/`) yourself — `team-yoel-v6-own-models-volumes` is already running separately via `team-run`.
- Always launch heavy jobs through `shared/overnight/launch` with memory/VRAM/time caps so total caps fit available RAM/VRAM.

## Continuous Queue (Run in Priority Order Whenever RAM/VRAM Opens Up)

### GPU Queue (RTX PRO 6000 — keep busy continuously until 08:00 UK)
1. **`n2-cl-syn-v6` (already running, ~05:15 UK):** 8-seed SynapseNet real-GT closed-loop with actual zero-NN `judge_v6_no_models` (`shared/night2/closed_loop_synapsenet_v6.py`). When it finishes, copy/push `shared/night2/out_closed_loop_synapsenet_v6.md` and update the Morning brief.
2. **GPU #2 — Expanded Lamella Closed-Loop Learning Curve (`shared/night2/closed_loop_lamella_curve.py`, 24G VRAM, ~1.5 h):**
   - Night 2's 4A proved a clear win at `K = 10` (`mc_diverse_1m` `3.38%` vs random `4.32%`), while `K = 3, 5` were underpowered.
   - Build a clean follow-up script (do NOT touch `closed_loop_lamella.py`) running **5 folds × 5 seeds** at higher budgets **`K ∈ {10, 15, 20}`** comparing `base`, `random` (3 draws), `arrival`, `mc_worst_1m`, `mc_diverse_1m`, **`mc_diverse_3m`** (3-model ensemble MaskCheck worst-first), and `oracle`. Produces a clean, statistically tight multi-budget learning curve for the write-up and video (`shared/night2/out_closed_loop_lamella_curve.md`).
3. **GPU #3 — 4th-Modality Closed-Loop Proof on MitoEM Mitochondria Real Labels (`shared/night2/closed_loop_mitoem.py`, 24G VRAM, ~1 h):**
   - Check `data/_work/overnight/t1/cache/` for cached MitoEM real-GT volumes (6 tissues, unseen 4th microscopy structure!).
   - Run the same paired closed-loop active retraining protocol (`base`, `random`, `arrival`, `mc_worst_3d`, `mc_v6_worst`, `oracle`) on MitoEM real labels (`shared/night2/out_closed_loop_mitoem.md`). Proves our zero-NN QC tool closes the loop on a 4th structure it was never designed for!
4. **GPU #4 (if time remains before 07:30 UK) — Reserve R2 Upper-Bound Ablation (`shared/night2/ablation_em2_onnx_zsmooth.py`, 16G VRAM, ~30 min):**
   - Strictly an ablation for the write-up (*"why weights still help on 1-mask 3D vs zero-NN on multi-mask"*): compare 6-metric error maps of `judge_v6` (ONNX), `judge_v6` + Z-smoothed ONNX logits (`EM-2`), and `judge_v7_zero_nn` on 1-mask and 3-mask vesicles & placenta (`shared/night2/out_ablation_em2.md`).

### CPU Queue (Run in Parallel Whenever RAM Caps Allow)
1. **`n2-j100-shards` (already running):** Wait for it to finish, push `out_judge100_own_audit.md`, and run `audit_night2.py`.
2. **CPU #2 — `judge_v7_zero_nn` Perturbation & Domain-Shift Robustness Suite (`shared/night2/robustness_v7.py`, 16G RAM, ~20 min):**
   - Test `judge_v7_zero_nn` under Gaussian noise, blur, brightness/contrast shifts, 16-bit rescaling, mask shift (8%), and mismatched masks across lamella + 3D (`shared/night2/out_robustness_v7.md`), giving exact v7 robustness numbers for the write-up.
3. **CPU #3 — Full App-Pipeline Triage & Time-Savings Simulation (`shared/night2/triage_savings_v7.py`, 16G RAM, ~20 min):**
   - Quantify exact human review workload reduction (Accept + `sure_then_big` + A/B question + Scene Overview After Accept) with 95% cluster CIs across Lamella, Vesicles, and Placenta (`shared/night2/out_triage_savings.md`), directly feeding the 2-page write-up and 2-minute video.
4. **CPU #4 — Harvest `team-yoel-v6-own-models-volumes` once it finishes:**
   - Read its outputs in `workspaces/yoel/judge-v6/out` (do not edit Yoel's workspace), summarize the v6 own-model vesicle + placenta numbers into the Morning brief alongside lamella.

## 08:00–08:30 UK Hard Wrap-Up (Non-Negotiable)
1. Stop launching new compute jobs at **08:00 UK**.
2. Run `uv run shared/night2/audit_night2.py` (confirm all pre-registered receipts audited cleanly).
3. Update `shared/night2/figures.py` and regenerate `shared/night2/figures/` to include the new 8-seed 4B v6, expanded 4A learning curve, and MitoEM/robustness visuals.
4. Write the final **Night 2 Morning Report** at the top of `docs/notes/2026-12-16-overnight-plan-night-2.md` with clear numbers, honest caveats, and the 09:00 team vote recommendations.
5. Push everything to `main` and stop at **08:30 UK**.
