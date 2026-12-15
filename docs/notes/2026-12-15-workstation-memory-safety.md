# Workstation: running heavy jobs without running out of memory

_2026-12-15 (updated 16:25), Will with Claude. Source: tested on the RTX PRO 6000 workstation (128 cores, 251 GB RAM, 15 GB swap).
Status: in place and running._

Run heavy jobs with `workspaces/will/tools/safe-run`. Teammates' jobs go through `shared/compute/README.md` (Will approves each, same caps). A watchdog service stops the largest experiment job before the
machine runs out of memory, so one job can no longer take down everyone's sessions.

## What happened

On 15 Dec a lamella sweep started 117 worker processes at once and the machine ran out of memory. The kernel killed
the job (exit 137) and also the Claude Code session, which stopped every background job and agent running from it.
The machine itself stayed up. A cache of full-size DINOv2 features (67 GB) also nearly filled the disk, which was at
97%. Keep big caches compressed or reduced.

## Second incident: the watchdog is not enough on its own

At 16:05 on 15 Dec the vesicle and placenta sweeps were killed again, this time by the kernel / `systemd-oomd`, which
killed processes in the GNOME Terminal slice that the agent sessions and their jobs ran from. The watchdog never acted
(nothing in its log). About 40 uncapped worker processes were running at once: two vesicle `bench.py` runs of 14
workers each, plus 12 placenta `signals.py` workers. Memory filled faster than the watchdog's 5 s check. And the jobs had no cap even where `safe-run` was used: it only
applied the cap when `systemctl --user is-system-running` said `running`, but its own first test (a job killed at its
cap) left a failed unit that turned the state to `degraded`, so from then on it silently ran jobs uncapped. Fixed:
`degraded` now counts, and the fallback prints a warning. If you see that warning, stop and fix it. **The
watchdog only catches slow growth; only a per-job cap (`safe-run`) stops a fast one.** Rules since then:

- **Every heavy job runs under `safe-run`, with a cap.** Keep the caps of all running jobs added together below the
  memory that is free (`free -g`), and then no job can push the machine into running out.
- **Don't add `MemoryHigh`.** Without swap it throttles a job to a near-standstill instead of killing it.
- **Name the job** (`safe-run -n my-job`), and check its peak with `systemctl --user show my-job.scope -p MemoryPeak`.
- After the restart, measured peaks were: vesicle `bench.py` with 8 workers 27 GB, vesicle `cnn.py train` 12 GB,
  placenta `signals.py` with 6 workers 21 GB. (Vesicle CNN training data is only 7.4 GB in memory, so the CNN was not
  the cause.)

## What is in place

| Tool | What it does |
|---|---|
| `workspaces/will/tools/safe-run -m 48G -n my-job -- uv run x.py` | Runs the job in its own systemd user scope, named `my-job.scope`, with a hard memory cap (no swap). Over the cap, only that job is killed. It also sets the job's OOM score to 1000, so the kernel kills it before anything else. |
| `workspaces/will/tools/oom-watchdog` | Running as the user service `oom-watchdog`. Every 5 s it marks every `uv run` job with OOM score 1000, so jobs are covered even without safe-run. When available memory drops below 24 GB, it stops the largest marked job: SIGTERM, then SIGKILL after 10 s. Logs to `data/_work/oom-watchdog.log`. |
| `workspaces/will/tools/mark-jobs` | Marks running `uv run` jobs by hand (the watchdog does this anyway). It never marks tool servers. |

Check and control the watchdog:

```
systemctl --user status oom-watchdog
tail data/_work/oom-watchdog.log
systemctl --user stop oom-watchdog          # stop it
systemd-run --user --unit=oom-watchdog "$PWD/workspaces/will/tools/oom-watchdog"   # start it (from a checkout)
```

## Habits

- **Size the worker pool by memory, not by cores.** Measure one worker's peak memory first.
- **Make long runs resumable.** Cache results per case on disk, so a killed run restarts where it stopped.
- **If a job dies with SIGTERM or SIGKILL,** look in `data/_work/oom-watchdog.log` first.
- **Don't commit a running job's log.** A later `git pull --rebase` replaces the file, and the job keeps writing to
  the deleted copy. Read it with `cat /proc/<pid>/fd/1`, or commit logs only after the job ends.
- **Watch the disk:** `df -h /`. The disk is shared with other work and close to full.
