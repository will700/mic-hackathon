# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "tifffile", "imagecodecs"]
# ///
"""Run lamella experiments in parallel on the dev images and rank them by how often they find the proofread label.

An experiment is one .py file, anywhere in the repo, that defines:

    def score(image, labels):
        # image:  (H, W) array as stored on disk (uint8 or uint16)
        # labels: (4, H, W) array of class ids, the 4 candidates in a shuffled order
        return four numbers, higher = more likely to be the proofread label

Run:  uv run shared/bench/run.py path/to/exp1.py path/to/exp2.py ... [-j WORKERS] [--limit N_IMAGES]

Only the dev images of shared/splits/lamella_split.json are used. The slot order is shuffled per image and the
experiment never sees slot letters, filenames or the key. Every run is appended to data/_work/bench/results.tsv.
"""
import argparse, csv, importlib.util, json, math, os, random, sys, time, traceback
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "AGENTS.md").exists())
LAM = ROOT / "data" / "fibsem"
_modules = {}   # per worker process


def load(path):
    if path not in _modules:
        sys.path.insert(0, str(Path(path).parent))   # an experiment may import helpers that sit next to it
        spec = importlib.util.spec_from_file_location(Path(path).stem, path)
        mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
        _modules[path] = mod
    return _modules[path]


def run_one(task):
    """One experiment on one image -> (path, image_id, top-1 credit, rank of proofread, seconds) or an error."""
    path, row, roles = task
    try:
        import numpy as np, tifffile
        order = random.Random(row["image_id"]).sample("ABCD", 4)   # same shuffle for every experiment
        image = tifffile.imread(LAM / row["image"])
        image = image[..., 0] if image.ndim == 3 else image
        labels = np.stack([tifffile.imread(LAM / row[f"label_{s}"]) for s in order])
        t0 = time.time()
        s = np.asarray(load(path).score(image, labels), dtype=float)
        secs = time.time() - t0
        if s.shape != (4,) or not np.isfinite(s).all():
            raise ValueError(f"score() must return 4 finite numbers, got {s!r}")
        t = [roles[x] for x in order].index("proofread")
        ties = (s == s[t]).sum() - 1                     # ties share the credit, so a constant score is exactly chance
        top1 = (s[t] == s.max()) / (1 + ties)
        rank = 1 + (s > s[t]).sum() + 0.5 * ties
        return path, row["image_id"], float(top1), float(rank), secs, None
    except Exception:
        return path, row["image_id"], 0.0, 4.0, 0.0, traceback.format_exc(limit=3)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("experiments", nargs="+")
    ap.add_argument("-j", type=int, default=os.cpu_count(), help="worker processes (use 1 for a model on one GPU)")
    ap.add_argument("--limit", type=int, help="quick look: only the first N dev images")
    a = ap.parse_args()

    split = json.load(open(ROOT / "shared" / "splits" / "lamella_split.json"))
    dev = set(split["dev"])
    cluster = {i: c["cluster_id"] for c in split["clusters"] for i in c["ids"]}
    bits = {i: c["bits"] for c in split["clusters"] for i in c["ids"]}
    key = {r["image_id"]: r for r in csv.DictReader(open(LAM / "key.csv"))}
    rows = [r for r in csv.DictReader(open(LAM / "data.csv")) if r["image_id"] in dev][: a.limit]
    paths = [str(Path(p).resolve()) for p in a.experiments]
    tasks = [(p, r, key[r["image_id"]]) for p in paths for r in rows]

    # ponytail: no per-experiment time limit; add one if a runaway experiment ever blocks the pool
    with ProcessPoolExecutor(a.j) as pool:
        done = list(pool.map(run_one, tasks, chunksize=max(1, len(tasks) // (a.j * 8))))

    out = ROOT / "data" / "_work" / "bench"; out.mkdir(parents=True, exist_ok=True)
    table = []
    extra = {}
    for p in paths:
        res = [d for d in done if d[0] == p]
        n = len(res); top1 = sum(d[2] for d in res) / n
        by_c, by_c8, by_c16 = {}, {}, {}
        for d in res:
            cid = cluster[d[1]]
            by_c.setdefault(cid, []).append(d[2])
            (by_c16 if bits[d[1]] == 16 else by_c8).setdefault(cid, []).append(d[2])
        c_means = [sum(v) / len(v) for v in by_c.values()]
        c_mean = sum(c_means) / len(c_means)
        c_se = math.sqrt(sum((x - c_mean) ** 2 for x in c_means) / max(len(c_means) * (len(c_means) - 1), 1)) if len(c_means) > 1 else 0.0
        b8 = 100 * sum(sum(v) / len(v) for v in by_c8.values()) / len(by_c8) if by_c8 else float("nan")
        b16 = 100 * sum(sum(v) / len(v) for v in by_c16.values()) / len(by_c16) if by_c16 else float("nan")
        errs = [d[5] for d in res if d[5]]
        rel = os.path.relpath(p, ROOT)
        extra[rel] = (100 * c_se, b8, b16)
        table.append(dict(
            experiment=rel, images=n, top1=100 * top1,
            se=100 * math.sqrt(top1 * (1 - top1) / n),
            top1_by_cluster=100 * c_mean,
            mean_rank=sum(d[3] for d in res) / n, sec_per_image=sum(d[4] for d in res) / n,
            failed=len(errs), error=errs[0].strip().splitlines()[-1] if errs else ""))
    table.sort(key=lambda r: (-r["top1_by_cluster"], -r["top1"]))

    log = out / "results.tsv"; new = not log.exists()
    with open(log, "a", newline="") as f:
        w = csv.DictWriter(f, ["when", *table[0]], delimiter="\t")
        if new: w.writeheader()
        for r in table: w.writerow(dict(when=time.strftime("%Y-%m-%d %H:%M"), **r))

    print(f"{len(rows)} dev images ({len(by_c)} sequences), {len(paths)} experiments, chance = 25.0% top-1 and mean rank 2.50\n")
    print(f"{'by seq':>7} {'±seqSE':>6} {'8-bit':>6} {'16-bit':>6} {'top-1':>7} {'rank':>5} {'s/img':>6} {'failed':>6}  experiment")
    for r in table:
        cse, b8, b16 = extra[r["experiment"]]
        print(f"{r['top1_by_cluster']:6.1f}% {cse:6.1f} {b8:5.1f}% {b16:5.1f}% {r['top1']:6.1f}% {r['mean_rank']:5.2f} "
              f"{r['sec_per_image']:6.2f} {r['failed']:6d}  {r['experiment']}  {r['error']}")
    print(f"\nlogged to {os.path.relpath(log, ROOT)}")


if __name__ == "__main__":
    main()
