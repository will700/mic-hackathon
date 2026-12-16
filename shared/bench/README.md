# Lamella experiment bench: run many ideas in parallel, one comparable number each

_2026-12-15, Yoel. Status: working prototype, tested on a laptop (8 cores, the 132 dev images, 3 experiments in
5 seconds). Not yet run on the GPU workstation. It is in `shared/` so anyone can change it: nothing here is fixed._

> **Will (from Yoel, 15 Dec):** this is for you to run on the workstation and change as you like, `run.py` included.
> It has only been run on a laptop so far. A first run there:
> 1. `git pull`, install `uv`, and check the lamella data is in `data/fibsem/` (commands in the root `README.md`).
> 2. `uv run shared/bench/run.py shared/bench/experiments/*.py`. `chance.py` should read exactly 25.0% and 2.50,
>    and `agreement.py` 33.3%.
> 3. For a model on the GPU add `-j 1`, and `--with torch` (or whatever it needs) after `uv run`.
>
> Your brightness check (58.3% on the 132 dev images; the 64.5% in its first run included the holdout, `docs/notes/2026-12-15-lamella-texture-check.md`) is not in here yet. As a `score`
> function it would be the number for new ideas to beat. If something breaks or the format gets in your way,
> change it; a line in this README saying what changed is enough.

**Run on the workstation (15 Dec, Will):** works as is with `-j 40`. Will's best lamella signal is in
`workspaces/will/sweep-lamella/bench_image_fit.py` (59.1% top-1, 50.1% by cluster) and `bench_image_fit_plain.py`
(58.3%): the number for new ideas to beat. Scores of all 32 signals: `docs/notes/2026-12-15-lamella-signal-sweep.md`.

Borrowed from Karpathy's autoresearch (https://github.com/karpathy/autoresearch): the scoring code is fixed and
nobody edits it, each idea is one small file, every idea gets the same single number, and every run is logged.

## Run it

```bash
uv run shared/bench/run.py shared/bench/experiments/*.py
```

Needs `uv` (https://docs.astral.sh/uv/) and the lamella data in `data/fibsem/` (download commands in the root
`README.md`). Options: `-j N` worker processes (default: all cores; use `-j 1` for a model that sits on one GPU),
`--limit N` for a quick look at the first N images. An experiment that needs extra packages:
`uv run --with torch shared/bench/run.py my_exp.py -j 1`.

## Write an experiment

One `.py` file anywhere in the repo (your own workspace, say) with one function:

```python
def score(image, labels):
    # image:  (H, W) array as stored on disk (uint8 or uint16)
    # labels: (4, H, W) class ids, the 4 candidates in a shuffled order
    return [s0, s1, s2, s3]   # higher = more likely the proofread label
```

The runner uses only the dev images (`shared/splits/`), shuffles the candidates the same way for every experiment,
and never shows the experiment a slot letter, filename or the key. Pass as many files as you like in one command;
they share the worker pool. A crash in one experiment is reported in its row and does not stop the others.

## Read the output

| Column | Meaning |
|---|---|
| top-1 | how often the top-scored candidate is the proofread one. Chance is 25%. |
| ± se | one standard error of top-1, treating images as independent (they are not, so it is optimistic) |
| by cluster | top-1 with each milling sequence counted once. If this is far below top-1, the idea is riding on a few big groups of near-identical frames. |
| rank | mean rank of the proofread label, 1 to 4. Chance is 2.50. |
| s/img | seconds per image inside `score` |

Runs are appended to `data/_work/bench/results.tsv` (local, not in git). Record results worth keeping in
`docs/notes/`.

`experiments/chance.py` checks the runner: it must print exactly 25.0% and 2.50. `experiments/agreement.py`
reproduces the baseline in `docs/notes/2026-12-15-lamella-first-numbers.md`.

## Fan out with agents

Ask your agent something like: "Take techniques 1 to 6 from `docs/notes/2026-12-15-label-free-evaluation-techniques.md`.
Start one subagent per technique. Each writes one experiment file in my workspace, runs it with the bench and
reports its row. Leave `run.py` alone." One file per idea means agents cannot overwrite each other.

## Changing the runner

Change `run.py` however you need. After a change, `experiments/chance.py` should still print exactly 25.0% and
2.50. If you change how the numbers are computed, rows already in `results.tsv` no longer compare with new ones.

_Updated 2026-12-16 (Will): printed leaderboard now sorts by `by seq` (cluster mean) and shows sequence-level SE (`±seqSE`) plus 8-bit / 16-bit per-sequence accuracy; `results.tsv` columns are unchanged for backward compatibility._

Lamella only for now. Vesicles and placenta need their own loader and score.
