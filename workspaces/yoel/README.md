# Yoel's workspace

Only Yoel and Yoel's Claude write here. Everyone can read it. Rules: `AGENTS.md`, "Workspaces".

## What's here

`draw-value/`: what an expert's answers alone can fix in a lamella mask, and what would need drawing.

`mockup/`: **worth a look.** Clickable mock-up of the product with placeholder scores, and its design system. Open
`mockup/app/index.html`, no setup.

`technique-example/`: one technique per pillar, run on one lamella image, with a picture. Explained in
`docs/notes/2026-12-15-deliverable-hld-proposal.md`, "What a technique is".

`judge-audit/`: **worth a look.** Forensic audit of Judge v5, unified leakage-free eval & torture suite (`eval_suite.py`), balanced 6-metric error-map harness (`eval_errormaps.py`), and consolidated **Judge v6** (`judge_v6.py:judge_v6`, passes `check-judge` & 27/27 torture tests). Full results: `docs/notes/2026-12-16-judge-audit-and-v6.md`.
`night2/`: **worth a look.** Pre-registered, self-auditing Night 2 experiment suite (`guards.py`, `closed_loop_lamella.py`, `closed_loop_synapsenet.py`, `audit_night2.py`) with hard anti-leakage/anti-sabotage assertions and SHA-256 receipts (`docs/notes/2026-12-16-overnight-plan-night-2.md`).
`judge-router/`: can the image tell us which technique to trust? Run `router.py`, then `one_checked_frame.py`. Findings:
`docs/notes/2026-12-15-judge-router.md`.

`pillar-combos/`: which pillar spots a bad lamella mask, alone and combined. Physics does it with one mask.
`given-masks/`: the overnight judge on the 3D masks we were given (16 Dec). Good with all masks together, fails with one.
`review-order/`: what an expert should check first: how sure the judge is says whether a place is a real mistake, its size does not (lamella, 16 Dec). **Worth a look:** `EVAL.md` tests orders with a perfect and three simulated experts: sure places first, then stop. `EVAL-2.md`: cleverer orders did not beat it; asking "which outline fits, A or B" got more right answers.
`lab-learns/`: can a person's first checks save later ones (16 Dec)? Yes for a lab with one model: a limit of its own, and one answer for a whole series of near-identical images. Not on the app's list of today.
`adaptive-triage/`: streaming triage & 3D region prioritization (16 Dec, all 5 tests complete). Includes Test 5 (Scene Overview After Accept with zero unseen accepts: cuts full reviews 100%→53.5–56.7%, 4.7–5.5% bad in accepted, entire 95% CI ≤9.3%), Test 4 (validates `judging.py`'s `sure_then_big` in 3D: 97–100% real bugs in top-5 regions on Placenta and Cryo-ET vesicles), Rank-CUSUM drift alert (50–82% detection, 2–8% false alarms), and standalone interactive replay `arena.html`.
`words/`: every text in the app, which ones go, and the words for each screen before and after (16 Dec). The changes to the page are not in yet.
`model-page/`: is the app's page "Where your models go wrong" true? Its main claims hold on lamella. **Worth a look:** which mask the judge puts first when there are only the three model masks (16 Dec).
`second-opinion/`: scoring one lamella mask with a small trained network (16 Dec). Failed, dropped.

The experiment bench moved to `shared/bench/` on 15 Dec so anyone can change it. The data explorer moved to `shared/explorer/` on 15 Dec (see `shared/README.md`).
- `overnight-checks/`: quick checks of the assumptions in Will's overnight plan (lamella dev). Results are in
  `docs/notes/2026-12-15-lamella-signal-sweep.md`. `proxy.py`, `shared_errors.py` and `vote_as_truth.py` are the 3D ones:
  `docs/notes/2026-12-15-3d-agreement-as-stand-in.md`.
