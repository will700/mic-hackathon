# Night 2: Useful Follow-Up Work After Primary Suite & Clean Stop Rule

_2026-12-17, Will. Read this once the primary Night 2 scripts (`n2-cl-lam`, `n2-j100-audit2`, `n2-e22-zero`, `n2-v7-em`) and `team-yoel-v6-own-models` are finished._

When the primary suite finishes early (likely ~03:00–04:00 UK), run **only** the bounded, high-value items below — in order — and then **stop cleanly** rather than inventing busywork until 08:30 UK.

Do **not** modify any pre-built `shared/night2/*.py` script whose SHA-256 is verified by `audit_night2.py`, do **not** open the 37 locked lamella holdout images, do **not** edit `shared/app/` or teammates' workspaces, and do **not** run Reserve R2 (neural upper-bound / external installs).

## Bounded Follow-Up Checklist (Run in Order)

1. **Full `judge_v7_zero_nn` Decision Scorecard (`shared/night2/out_v7_scorecard.md`):**
   - Run `eval_suite.py` (torture + full dev/labelled ranking) and `eval_errormaps.py` (all 3 datasets, `check` / `labelled`) comparing `judge_v6` (with weights), `judge_v6_no_models`, and `judge_v7_zero_nn` side by side in one clean table.
   - Once `team-yoel-v6-own-models` finishes (never launch it yourself; read its output), run the same own-model evaluation (`workspaces/yoel/judge-v6/own_models.py` or a read-only harness calling `judge_v7_zero_nn`) so the 09:00 team vote has both given-mask and own-model numbers for `v7` vs `v6` in one place.

2. **Fix EM-3's Red-Overlay Calibration (`>= 0.5` threshold) — Strictly on `look`, Single-Shot Check on `check`:**
   - EM-3 passed its ranking gates (`Top-3 9.5% -> 47.1%`, `AP 0.077 -> 0.154`, `R@10% 85.4% -> 94.8%`), *except* its `Red >= 0.5` area shrank to `0.2%` of pixels (`6.9%` recall vs `84.3%` baseline), making it too faint as a visual red overlay.
   - Write a small standalone script `shared/night2/calibrate_em3_red.py` that fits a simple monotone rescaling strictly on lamella `look` (targeting ~2–3% red area / strong Red F1 while preserving exact pixel rank order, so AP/AUC/R@10%/Top-3 are unchanged), then runs one locked check on `check`.
   - If Red F1 & recall improve cleanly without collapsing precision, fold the monotone curve into `shared/night2/judge_v7_zero_nn.py` and re-run `test_judge_v7.py` + `maskcheck check-judge` + `eval_errormaps.py`.

3. **Objective 4A & 4B Failure-Mode Diagnostics (`shared/night2/out_closed_loop_diagnostics.md`):**
   - Inspect *which* lamella images (4A) and SynapseNet volumes (4B) MaskCheck selected vs Random/Arrival: break down gains by broken-case clusters vs already-working cases, and compute exact human review time saved by `mc_diverse_patch` quick-fixes vs full relabelling. Keep the write-up honest and airtight against judge questions.

4. **Reserve R1 — Offline Stress-Test of Sequential Conformal Risk Control (RCPS) (`shared/night2/out_r1_rcps_audit.md`):**
   - Run an offline simulation against the 11 failure/attack scenarios in `workspaces/yoel/design-critics/attack-learn.md`. Report plainly which attacks RCPS stops and which remain fundamentally unsolvable without human review (for the "Future Work / Safety Bounds" section of the 2-page write-up — never for `shared/app/`).

5. **Rung 4 Deliverables (Publication Figures, Unrun Holdout Script, Final Report):**
   - Save clean write-up/video figures under `shared/night2/figs/`:
     - Closed-loop active retraining curves (4A Lamella + 4B SynapseNet with 95% CIs, highlighting `mc_diverse_patch`).
     - Zero-NN error-map summary + 2–3 visual overlays (`v6` vs `v7_zero_nn` on lamella `check` and placenta `WL011`/`WL019`).
     - Vesicle E22 Risk-Coverage curve (given vs 11 own models vs SynapseNet).
   - Build the **unrun** 1-command `shared/night2/eval_holdout_locked.py` comparing `{v5, v6, v7_zero_nn, judge100}` on the 37 locked lamella holdout images (syntax/import check ONLY — **NEVER run it or read any holdout image**).
   - Run `uv run shared/night2/audit_night2.py` (must PASS!).
   - Write the final Night 2 Morning Report at the top of `docs/notes/2026-12-16-overnight-plan-night-2.md` (with plain numbers, caveats, and a clear 09:00 YES/NO recommendation on `judge_v7_zero_nn`).

## Clean Stop Rule (Mandatory)

As soon as Items 1–5 are complete and pushed to `main` (or at **08:30 UK**, whichever comes **first**):
1. Mark `shared/night2/STATE.md` as `DONE` with a 3-line summary and push to `main`.
2. Create the stop sentinel so `night2-keepalive.timer` shuts itself down cleanly instead of spawning empty sessions:
   ```bash
   touch /home/will/code/mic-hackathon/data/_work/night2/STOP
   ```
3. End your turn.
