# Workstation: running heavy jobs without running out of memory

_2026-12-15, Will with Claude. Source: tested on the RTX PRO 6000 workstation (128 cores, 251 GB RAM, 15 GB swap).
Status: in place and running._

Run heavy jobs with `workspaces/will/tools/safe-run`. A watchdog service stops the largest experiment job before the
machine runs out of memory, so one job can no longer take down everyone's sessions.

## What happened

On 15 Dec a lamella sweep started 117 worker processes at once and the machine ran out of memory. The kernel killed
the job (exit 137) and also the Claude Code session, which stopped every background job and agent running from it.
The machine itself stayed up. A cache of full-size DINOv2 features (67 GB) also nearly filled the disk, which was at
97%. Keep big caches compressed or reduced.

## What is in place

| Tool | What it does |
|---|---|
| `workspaces/will/tools/safe-run -m 48G -- uv run x.py` | Runs the job in its own systemd user scope with a hard memory cap (no swap). Over the cap, only that job is killed. It also sets the job's OOM score to 1000, so the kernel kills it before anything else. |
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
- **Watch the disk:** `df -h /`. The disk is shared with other work and close to full.
