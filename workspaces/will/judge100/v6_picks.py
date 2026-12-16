"""Judge v6 (workspaces/yoel/judge-audit/judge_v6.py, unchanged) on the 4 given masks of the 132 dev lamella images: its rank_score per mask, by role.
usage (repo root): uv run --project shared/app python workspaces/will/judge100/v6_picks.py [WORKERS]  -> data/_work/judge100/v6_lamella.csv"""
import csv, json, os, sys
from concurrent.futures import ProcessPoolExecutor
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../..")); R = os.path.join(ROOT, "data/fibsem/")
ROLES = ["proofread", "model_1", "model_2", "model_3"]


def one(i):
    import tifffile, numpy as np
    sys.path.insert(0, os.path.join(ROOT, "workspaces/yoel/judge-audit")); from judge_v6 import judge_v6
    row = {r["image_id"]: r for r in csv.DictReader(open(R + "data.csv"))}[i]; key = {r["image_id"]: r for r in csv.DictReader(open(R + "key.csv"))}[i]
    slot = {key[s]: s for s in "ABCD"}; order = np.random.default_rng(int(i[4:])).permutation(4)   # shuffled, so a tie cannot favour the corrected mask
    ms = [tifffile.imread(R + row["label_" + slot[ROLES[k]]]) for k in order]
    out = judge_v6(tifffile.imread(R + row["image"]), ms, "lamella"); sc = [None] * 4
    for k, r in zip(order, out["masks"]): sc[k] = r["rank_score"]
    return [i] + sc + [out["verdict"]["balanced"]]


if __name__ == "__main__":
    dev = sorted(json.load(open(os.path.join(ROOT, "shared/splits/lamella_split.json")))["dev"])
    with ProcessPoolExecutor(int(sys.argv[1]) if len(sys.argv) > 1 else 24) as ex: rows = list(ex.map(one, dev))
    with open(os.path.join(ROOT, "data/_work/judge100/v6_lamella.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["image_id"] + ROLES + ["verdict_balanced"]); w.writerows(rows)
    print("corrected mask first, per image: %.1f%%" % (100 * sum(max(range(4), key=lambda k: r[1 + k]) == 0 for r in rows) / len(rows)))
