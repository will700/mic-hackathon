# Night 2 Pre-Registered, Self-Auditing Experiment Suite (`workspaces/yoel/night2/`)

_2026-12-16, Yoel with Gemini. Plan & Opus Anti-Sabotage Operator Contract: `docs/notes/2026-12-16-overnight-plan-night-2.md`._

Pre-built, immutable scripts with runtime anti-leakage assertions (`guards.py`) and SHA-256 audit receipts (`audit_night2.py`) so an overnight Opus orchestrator on Will's workstation cannot silently shrink models, drop paired arms, cut epochs, or log broken runs as negative results.

## Files
- `guards.py`: Hard assertions (`assert_no_holdout`, `assert_no_seq_leak`, `assert_no_labelled_3d`, `assert_training_healthy`), paired `cluster_bootstrap_ci`, and SHA-256 `stamp_result`.
- `closed_loop_lamella.py`: **Objective 4A** — Lamella closed-loop active retraining (5 sequence-grouped folds × 3 seeds × `K ∈ {3, 5, 10}` × 6 strictly paired strategies including app-native `mc_diverse_patch` quick-fixes and `oracle`).
- `closed_loop_synapsenet.py`: **Objective 4B** — 3D Cryo-ET SynapseNet real-label closed-loop active retraining (3 seeds × `K ∈ {3, 5}` × 4 paired strategies, `0.75 BCE + 0.25 Dice`, 18 untouched `sealed` real-GT tomograms).
- `audit_night2.py`: 5-second verifier checking every `receipt_*.json` for SHA-256 integrity, `smoke=False`, and `all_passed=True`.
- `deviations.md`: Mandatory log of any crash-fix or time-box park (must state `"0 deviations from Gemini spec"` if none).

## Verbatim Workstation Commands
See Section 5 of `docs/notes/2026-12-16-overnight-plan-night-2.md`.
