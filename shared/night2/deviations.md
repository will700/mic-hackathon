# Night 2 Deviations Log

_Every crash-fix, OOM adjustment, or time-box park during Night 2 MUST be logged below with exact timestamp, commit hash, traceback, and reason. Do NOT modify pre-registered hyperparameters silently._

- **Status:** 3 deviations so far (below). Initialized 2026-12-16, 21:55 UTC.

- **2026-12-16 23:54 UK, `n2-em0` (runner):** the plan's verbatim command passes `--3d-split sealed` to `workspaces/yoel/judge-audit/eval_errormaps.py`, whose argparse accepts only `labelled` or `unlabelled` (its own docstring calls the unlabelled given volumes "sealed"). It exited 2 at once: `eval_errormaps.py: error: argument --3d-split: invalid choice: 'sealed' (choose from labelled, unlabelled)`. Relaunched unchanged except `--3d-split unlabelled`, as `n2-em0b`. No script edited (it is Yoel's workspace).

- **2026-12-17 00:13 UK, `n2-e22-zero` (runner):** launched with memory cap 32 GB instead of the plan's 48 GB, because Will's rule for tonight keeps new CPU jobs at ≤ 32 GB until Yoel's `team-yoel-v6-own-models` (64 GB) runs or has finished, and it had not started. Script and arguments unchanged. (`zero_nn_3d.py` on similar volumes peaked at 4.4 GB.) If it is killed for memory, it is rerun at 48 GB once allowed.

- **2026-12-17 00:20 UK, `n2-j100-audit` (runner):** hit its 1 h time cap (exit 124) with no output; the script caches nothing and prints only at the end, so nothing was saved (it ran on ~44 CPU cores; the plan's 15 min estimate was far off). Relaunched unchanged as `n2-j100-audit2` with a 3 h cap. Script and arguments unchanged.
