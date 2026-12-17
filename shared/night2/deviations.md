# Night 2 Deviations Log

_Every crash-fix, OOM adjustment, or time-box park during Night 2 MUST be logged below with exact timestamp, commit hash, traceback, and reason. Do NOT modify pre-registered hyperparameters silently._

- **Status:** 5 deviations so far (below). Initialized 2026-12-16, 21:55 UTC.

- **2026-12-16 23:54 UK, `n2-em0` (runner):** the plan's verbatim command passes `--3d-split sealed` to `workspaces/yoel/judge-audit/eval_errormaps.py`, whose argparse accepts only `labelled` or `unlabelled` (its own docstring calls the unlabelled given volumes "sealed"). It exited 2 at once: `eval_errormaps.py: error: argument --3d-split: invalid choice: 'sealed' (choose from labelled, unlabelled)`. Relaunched unchanged except `--3d-split unlabelled`, as `n2-em0b`. No script edited (it is Yoel's workspace).

- **2026-12-17 00:13 UK, `n2-e22-zero` (runner):** launched with memory cap 32 GB instead of the plan's 48 GB, because Will's rule for tonight keeps new CPU jobs at ≤ 32 GB until Yoel's `team-yoel-v6-own-models` (64 GB) runs or has finished, and it had not started. Script and arguments unchanged. (`zero_nn_3d.py` on similar volumes peaked at 4.4 GB.) If it is killed for memory, it is rerun at 48 GB once allowed.

- **2026-12-17 00:20 UK, `n2-j100-audit` (runner):** hit its 1 h time cap (exit 124) with no output; the script caches nothing and prints only at the end, so nothing was saved (it ran on ~44 CPU cores; the plan's 15 min estimate was far off). Relaunched unchanged as `n2-j100-audit2` with a 3 h cap. Script and arguments unchanged.

- **2026-12-17 03:20 UK, `n2-j100-audit2` (runner):** hit its 3 h cap too (exit 124), again with nothing saved (Yoel's `team-yoel-v6-own-models` run shared the CPU at normal priority until 03:11). Relaunched unchanged as `n2-j100-audit3` with the launcher's maximum, 4 h (ends ~07:20). If that fails too, Track 0.4 is reported as not measured tonight.

- **2026-12-17 04:20 UK, Track 0.4 (runner):** stopped `n2-j100-audit3` (my own job) after timing one draw: `judge_with_learned_pick` runs its 5 networks with onnxruntime on the CPU (no GPU build of onnxruntime here; installing one would be a download), ~47 s for a 4-mask call and ~80 s per draw on 16 cores, so the audit's 396 serial draws need ~9–10 h and could never finish inside the 4 h launcher limit. Wrote `shared/night2/judge100_own_audit_sharded.py`: it replays the audit's random generator in the same order (same seed, images, skip rule, pools and slot shuffles; checked: 396 draws), judges them in 7 shards of 17 pinned cores, and merges with the audit's own aggregation lines into the same report and receipt names. Judges, pools and metrics unchanged; only the schedule. Launched as `n2-j100-shards` (cap 64 GB, 3 h).
