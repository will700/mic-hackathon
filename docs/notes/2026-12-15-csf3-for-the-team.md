# CSF3: running stretch-goal jobs on the university cluster

_2026-12-15, Will with Claude. Source: Will's CSF3 work in his PhD repository, the parts tried and tested between May and
December 2026 (starter kit, job files, queue records), adapted for this repository. Status: the job files here were tested
on a laptop only, never on CSF3. Read the "What is not known" list before the first submit._

CSF3 is the University of Manchester's cluster. The queue is slow and there is no promise a job starts before the deadline,
so **CSF3 is only for extras**. This note says what goes there, how to get a job running, and the traps that cost Will runs.

## What goes where (Will, 15 Dec)

| Work | Where |
|---|---|
| Anything the submission depends on: the overnight plan's main tracks, the judgement layer, the results we report | **Will's workstation** (RTX PRO 6000), started with `shared/overnight/launch` |
| Stretch goals and nice-to-haves: extra models for track 1, outside datasets, the heavy yardstick, ideas from `2026-12-15-ambitious-ideas.md` | **CSF3**, not the workstation, so they never take the workstation from key work |

- **No result we need may exist only on CSF3.** If a CSF3 job turns out to matter, it moves to the workstation.
- **Will's CSF3 account is low priority** because he has used it heavily, so the CSF3 jobs go on **Yoel's** account (or
  whoever on the team has one).

## The queue: expect hours to days

- In November Will's GPU jobs waited **about 4 days** to start. They were released on 23 Nov and started on 27 Nov. Short
  jobs waited days too.
- GPU jobs are charged to a shared account called `gpu-free`. `sshare -U` shows your rank on the `gpu-free` line (Will's was
  0.507 on 30 Nov). The other line, the processor account, does not apply to GPU jobs.
- The deadline is 18 Dec 04:59 UK. **A job submitted after about the morning of 16 Dec may not start in time.** Submit early,
  and submit only what someone will read.
- **Processor-only jobs** (`-p multicore`) may start much sooner than GPU jobs. Nobody has measured it. Much of our work is
  scoring on processors (the signal sweeps), so test this first.
- Shorter time limits (`-t`) tend to start sooner. Asking for both GPU types (`-p gpuA,gpuL`) takes whichever is free.

**First thing to do:** submit a tiny processor job and a tiny GPU job (step 5 below) and note when each starts. Then we know
whether CSF3 is useful this week. Record the waits in this note.

## Step by step

An agent cannot log in for you: the login needs your password and a Duo push. Your agent writes blocks of commands to
paste. Will's rule for his agents is that they never run ssh themselves. For Yoel's agent, that is Yoel's call.

**1. Account and access.** You need a CSF3 account (requested through the University's Research IT pages). Off campus,
turn on the University VPN first or ssh just hangs. **[?] Yoel: do you have an account? If not, ask for one now; it can take
a day or more.**

**2. One login for the session.** Add this to `~/.ssh/config` on your own machine, then `ssh csf3` once (one Duo push). Every
later ssh and rsync reuses that connection for 4 hours.

```
Host csf3
  HostName csf3.itservices.manchester.ac.uk
  User <your CSF3 username>
  ControlMaster auto
  ControlPath ~/.ssh/cm-%r@%h:%p
  ControlPersist 4h
```

**3. Copy the code up (from your machine, in a worktree of this repo).** The repository is private, so CSF3 cannot clone
it. Copy it instead. Never use `--delete`, because it removes results on CSF3 that are not on your machine.

```bash
ssh csf3 'mkdir -p ~/scratch/mic/repo'
rsync -avP --exclude data --exclude .git --exclude .claude ./ csf3:scratch/mic/repo/
```

**4. Data (once, on the CSF3 login node).** The login node has internet, so download straight from Zenodo with the
`curl` lines in `README.md`, into `~/scratch/mic/repo/data/`. Unzip as on your machine, and fetch only the datasets the job
needs. Never fetch Zenodo record 21804785 (organisers' ban). Scripts find the data through the same `data/` folder as at
home.

**5. Set up and test (on CSF3).**

```bash
cd ~/scratch/mic/repo
bash shared/csf3/setup.sh                                  # first time: installs uv, makes logs/ and data/_work/
bash shared/csf3/setup.sh path/to/script.py                # after every upload: caches that script's packages
sbatch -J test-cpu shared/csf3/cpu.sbatch python3 -c 'print("hello")'
sbatch -J test-gpu shared/csf3/gpu.sbatch python3 -c 'print("hello")'
squeue --me --start                                        # PD = waiting, R = running; --start shows a guess if Slurm has one
```

Then the real job, for example:

```bash
sbatch -J t1-lamella-unet shared/csf3/gpu.sbatch uv run --script workspaces/yoel/.../train.py --fold 3 --out data/_work/csf3/t1-lamella-unet
```

**6. Watch it.**

```bash
squeue --me                                                # what is waiting or running
tail -f logs/<name>_<jobid>.out                            # the log, live (Ctrl-C stops the tail, not the job)
sacct -j <jobid> --format=JobID,State,Elapsed,MaxRSS       # once ended: how, and peak memory
scancel <jobid>                                            # stop it
```

COMPLETED can still hide a Python error, so read the log. OUT_OF_MEMORY means raise `--mem`. TIMEOUT means the job was
killed with no resume. A job gone within a minute died at start: `tail -30` its log.

**7. Bring results back (from your machine, in the main checkout, which holds the real `data/`).**

```bash
rsync -avP csf3:scratch/mic/repo/data/_work/csf3/ data/_work/csf3/
```

Results stay in `data/` (git-ignored), as on the workstation. Write what they show in a note, as for any run.

## What the job files do (`shared/csf3/`)

| File | Job |
|---|---|
| `gpu.sbatch` | 1 card (A100 or L40S), 8 cores, 64 GB, 4 h. Runs the command after it |
| `cpu.sbatch` | 16 cores, 64 GB, 4 h, no card |
| `run.sh` | Called by both. Refuses to run outside the repo copy. Runs offline from the package cache, limits threads to the cores granted, and logs start, exit code and end |
| `setup.sh` | Login node only: installs uv, makes the folders, caches each script's packages |

Change a resource for one job on the command line, for example `sbatch --mem=120G -t 08:00:00 -J ... shared/csf3/gpu.sbatch ...`.

## Traps that cost Will runs

- **Compute nodes have no internet.** A script whose packages were not cached by `setup.sh` fails at start. `run.sh` sets
  `UV_OFFLINE=1`, so it fails at once with a clear message instead of hanging.
- **gpuA refuses more than 125 GB of host memory per card.** Twelve of Will's jobs were refused at submit on 8 Dec.
- **At most 4 cards run per person.** Extra jobs wait behind them, which is fine: keep useful ones waiting.
- **Scratch is not backed up and is wiped after about 3 months untouched.** Bring results back the same day.
- **A timeout loses the whole run.** Save each case as it finishes and skip cases already done on a restart, as the
  overnight plan asks of every job (4 hours per job at most).
- **Pasting into the wrong window.** Lines "from your machine" have been pasted into the CSF3 login more than once. Check
  where you are before pasting.
- **`shared/overnight/launch` does not work on CSF3** (it needs the workstation's systemd). Slurm does its job there: give
  the inner `uv run ...` command to the job file.
- **Ask for honest amounts.** A modest request starts sooner than a big one.

## What is not known (check on the first run)

- The wait for processor jobs and for GPU jobs on Yoel's account this week.
- Whether the `uv` installer works on the CSF3 login node. Will used conda (`module load apps/binapps/conda/miniforge3/25.9.1`),
  which is known to work if uv does not.
- Whether the PyTorch from PyPI matches the CSF3 cards' driver. It did for Will's pty-chi runs, but that is not checked here.
