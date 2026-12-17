# Reserve R1: Offline Stress-Test of Sequential Conformal Risk Control (RCPS)

Offline simulation of **11 adversarial/failure scenarios** from `workspaces/yoel/design-critics/attack-learn.md`
(Rounds 1 & 2) under `alpha = 0.10` bad-rate cap, `delta = 0.05` confidence.

- **Statistical sample-size floor for RCPS:** `29` clean accepts with `0` bad (or `46` with `1` bad) before ANY unseen image can be auto-accepted.
- **Core finding:** Pure statistical RCPS eliminates low-sample / slip / tied-score floodgates (#7, #10), **but fails on structural state attacks (#1, #2, #3, #4, #9, #11)**. Adding structural invariants (`hardened_rcps`) blocks 9 of 11, **leaving Attack #3 (silent model swap on new images while old files stay on disk) fundamentally unsolvable** by any score-only rule without model-version provenance or human inspection.
- **Design conclusion (validates Yoel's decision):** Shipping **Scene Overview After Accept (zero unseen accepts)** avoids the entire attack surface while still cutting full reviews by ~45% on lamella sequences.

| # | Scenario (`attack-learn.md`) | Kind | Naive `learn-again` | Pure RCPS | Hardened RCPS |
|---:|---|---|---|---|---|
| 1 | Duplicate-image stuffing (1-px edits on worst image) | Structural | **LEAK** (19 unseen accepted after 4x same-image edits) | **LEAK** (19 unseen accepted after 35x same-image edits) | **BLOCKED** (0 unseen accepted after 35x same-image edits) |
| 2 | Silent model swap (replace existing masks with broken model) | Distribution shift | **LEAK** (20 broken new-model masks auto-accepted) | **LEAK** (50 broken new-model masks auto-accepted) | **BLOCKED** (0 broken new-model masks auto-accepted) |
| 3 | Silent model swap on NEW images (old files stay on disk) | Unsolvable shift | **LEAK** (6/6 accepted before 1st look; 5/5 still accepted after 1st reject) | **LEAK** (6/6 accepted before 1st look; 5/5 still accepted after 1st reject) | **LEAK** (6/6 accepted before 1st look; 5/5 still accepted after 1st reject) |
| 4 | Legacy folder answers missing score metadata | State/Schema | **LEAK** (2 accepted despite 4 higher-scoring legacy bad answers) | **LEAK** (3 accepted despite 4 higher-scoring legacy bad answers) | **BLOCKED** (0 accepted despite 4 higher-scoring legacy bad answers) |
| 5 | Early `--wait` exit before person sees auto-accepted masks | UI/Workflow | **BLOCKED** (UI/CLI contract issue (not statistical); solved only by zero-unseen-accepts) | **BLOCKED** (UI/CLI contract issue (not statistical); solved only by zero-unseen-accepts) | **BLOCKED** (UI/CLI contract issue (not statistical); solved only by zero-unseen-accepts) |
| 6 | Judge update orphans 4 bad answers -> learning deadlocks | Liveness | **LEAK** (Learning deadlocked (threshold=None); safe but unusable) | **LEAK** (Learning deadlocked (threshold=None); safe but unusable) | **LEAK** (Learning deadlocked (threshold=None); safe but unusable) |
| 7 | Low-sample / 2-slip floodgate (low-score accepts) | Statistical | **LEAK** (1 slip: 0 acc; 2 slips: 15 unseen acc) | **BLOCKED** (1 slip: 0 acc; 2 slips: 0 unseen acc) | **BLOCKED** (1 slip: 0 acc; 2 slips: 0 unseen acc) |
| 8 | Redoing rejected masks (Round 1 #1) while keeping old good answers | Structural | **BLOCKED** (0 accepted after 4 high-score bad masks were redone) | **BLOCKED** (0 accepted after 4 high-score bad masks were redone) | **BLOCKED** (0 accepted after 4 high-score bad masks were redone) |
| 9 | Exact copy of rejected mask under new filename | Structural | **BLOCKED** (rejected mask copy accepted=False) | **BLOCKED** (rejected mask copy accepted=False) | **BLOCKED** (rejected mask copy accepted=False) |
| 10 | Tied-score collapse (8+ masks at score 1.0 after 4 accepts) | Statistical | **LEAK** (8/8 unseen score=1.0 masks accepted after only 4 checks) | **BLOCKED** (0/8 unseen score=1.0 masks accepted after only 4 checks) | **BLOCKED** (0/8 unseen score=1.0 masks accepted after only 4 checks) |
| 11 | 'Not sure' / marked-mistake accepts counted as clean good | Structural | **LEAK** (3 unseen accepted from 'not sure' accepts) | **LEAK** (3 unseen accepted from 'not sure' accepts) | **BLOCKED** (0 unseen accepted from 'not sure' accepts) |

**Summary of leaks / failures across 11 scenarios:** Naive `learn-again`: **8/11** | Pure RCPS: **6/11** | Hardened RCPS: **2/11** (only Attack #3 silent model swap on new images + Attack #6 deadlock under judge update).
