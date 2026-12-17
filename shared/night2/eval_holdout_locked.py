# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "scipy", "scikit-learn", "scikit-image", "tifffile", "imagecodecs"]
# ///
"""ONE locked run of the frozen judges on the 37 lamella holdout images. NOT RUN. Needs all four of us to say yes first.

Written 17 Dec ~02:15 UK by the Night 2 runner, for the team vote in AGENTS.md ("The 37 lamella holdout images: one locked run,
once the judges are frozen?", Fred's proposal of 16 Dec 20:45). Its rules, as proposed there:
  - name the judges before the run (below, `JUDGES`); run each once; report every number; change no judge afterwards and do not
    use the result to choose between them;
  - compare the judges with each other on the holdout; never set a holdout number beside a dev number (the holdout looks easier:
    image fit about 86% there by the audit's estimate against 58% on dev; three early analyses scored all 169 images).

What it measures, per judge, on the 4 given masks of each image (slots shuffled with the same seed rule as eval_suite.py):
  - corrected (proofread) mask put first: per image, and per milling sequence with a 95% cluster-bootstrap interval;
  - wrong pixels (%) of the mask put first, and of the best of the 3 model masks when the 3 model masks alone are judged.

Usage:
  uv run shared/night2/eval_holdout_locked.py --dev-dry-run                 # plumbing test on 8 dev images; never opens the holdout
  uv run shared/night2/eval_holdout_locked.py --team-yes "Will, Yoel, Fred, Giorgia, <date>"   # THE locked run, once
The locked run refuses to start if its output already exists (one run only).
"""
from __future__ import annotations

import argparse
import csv
import importlib
import importlib.util
import json
import pathlib
import sys
import time
from collections import defaultdict

import numpy as np
import tifffile

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "shared/app"))
import guards  # noqa: E402

JUDGES = {  # frozen list; edit only BEFORE the team says yes, never after the run
    "v7_app": "mask_inbox.judge.v7:judge",
}
OUT_LOCKED = HERE / "out_holdout_locked.json"
OUT_DRY = REPO / "data/_work/night2/holdout_dry_run.json"


def load_fn(name: str, spec: str):
    path, fn = spec.split(":")
    if not path.endswith(".py"):
        return getattr(importlib.import_module(path), fn)
    p = REPO / path
    sys.path.insert(0, str(p.parent))
    sp = importlib.util.spec_from_file_location(f"holdout_judge_{name}", p)
    mod = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(mod)
    return getattr(mod, fn)


def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--dev-dry-run", action="store_true")
    g.add_argument("--team-yes", type=str, help="who said yes and when, recorded in the output")
    args = ap.parse_args()

    split = guards.load_lamella_split()
    seq_of = guards.lamella_seq_map()
    if args.dev_dry_run:
        ids = sorted(split["dev"])[::17][:8]
        guards.assert_no_holdout(ids, "eval_holdout_locked dry run")
        out_p = OUT_DRY
    else:
        names = [s.strip() for s in args.team_yes.split(",")]
        if not all(any(n.lower() in x.lower() for x in names) for n in ("Will", "Yoel", "Fred", "Giorgia")):
            sys.exit("REFUSED: --team-yes must name all four (Will, Yoel, Fred, Giorgia) and the date.")
        if OUT_LOCKED.exists():
            sys.exit(f"REFUSED: {OUT_LOCKED.name} exists; the locked run happens once.")
        ids = sorted(split["holdout"])
        assert len(ids) == 37, len(ids)
        out_p = OUT_LOCKED

    rows = {r["image_id"]: r for r in csv.DictReader(open(REPO / "data/fibsem/data.csv"))}
    keys = {r["image_id"]: r for r in csv.DictReader(open(REPO / "data/fibsem/key.csv"))}
    fns = {n: load_fn(n, s) for n, s in JUDGES.items()}

    per = {n: {"first": defaultdict(list), "first_8": defaultdict(list), "first_16": defaultdict(list),
               "err_first4": defaultdict(list), "lost3": defaultdict(list), "sec": [],
               "verdicts3": {m: {"accept": 0, "accept_bad_04": 0, "accept_bad_10": 0, "reject": 0, "reject_bad_04": 0, "review": 0}
                             for m in ("cautious", "balanced", "lenient")}} for n in JUDGES}
    t0 = time.time()
    for iid in ids:
        r, k = rows[iid], keys[iid]
        raw = tifffile.imread(REPO / "data/fibsem" / r["image"])
        bits16 = raw.dtype == np.uint16 or int(raw.max(initial=0)) > 255
        slots = ["A", "B", "C", "D"]
        masks = [tifffile.imread(REPO / "data/fibsem" / r[f"label_{s}"]) for s in slots]
        roles = [k[s] for s in slots]
        perm = np.random.default_rng(int(iid.split("_")[1]) * 7919 + 13).permutation(4)
        masks4 = [masks[i] for i in perm]
        roles4 = [roles[i] for i in perm]
        truth = masks[roles.index("proofread")]
        err4 = [100.0 * float((m != truth).mean()) for m in masks4]
        model_idx = [i for i, ro in enumerate(roles4) if ro != "proofread"]
        masks3 = [masks4[i] for i in model_idx]
        err3 = [err4[i] for i in model_idx]
        sq = seq_of[iid]
        for n, fn in fns.items():
            t1 = time.time()
            o4 = fn(raw, masks4, "lamella")
            top = int(np.argmax([m["rank_score"] for m in o4["masks"]]))
            o3 = fn(raw, masks3, "lamella")
            top3 = int(np.argmax([m["rank_score"] for m in o3["masks"]]))
            per[n]["sec"].append(time.time() - t1)
            hit = int(roles4[top] == "proofread")
            per[n]["first"][sq].append(hit)
            per[n]["first_16" if bits16 else "first_8"][sq].append(hit)
            per[n]["err_first4"][sq].append(err4[top])
            per[n]["lost3"][sq].append(err3[top3] - min(err3))
            bad04, bad10 = err3[top3] >= 0.4, err3[top3] >= 1.0
            for mode in ("cautious", "balanced", "lenient"):
                v = o3["verdict"][mode]
                vm = per[n]["verdicts3"][mode]
                vm[v] += 1
                if v == "accept":
                    vm["accept_bad_04"] += int(bad04)
                    vm["accept_bad_10"] += int(bad10)
                elif v == "reject":
                    vm["reject_bad_04"] += int(bad04)
        print(f"{iid} done [{time.time() - t0:.0f}s]", flush=True)

    res = {"images": len(ids), "sequences": len({seq_of[i] for i in ids}), "judges": JUDGES,
           "mode": "dev_dry_run" if args.dev_dry_run else "LOCKED_HOLDOUT", "team_yes": args.team_yes,
           "timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "git_head": guards.git_head(), "results": {}}
    for n, d in per.items():
        img_first = float(np.mean([v for vs in d["first"].values() for v in vs]))
        img_first_8 = [v for vs in d["first_8"].values() for v in vs]
        img_first_16 = [v for vs in d["first_16"].values() for v in vs]
        res["results"][n] = {
            "corrected_first_per_image": img_first,
            "corrected_first_count": [int(sum(v for vs in d["first"].values() for v in vs)), len(ids)],
            "corrected_first_per_sequence": guards.cluster_bootstrap_ci({s: float(np.mean(v)) for s, v in d["first"].items()}),
            "bit8_first_count": [int(sum(img_first_8)), len(img_first_8)],
            "bit8_first_per_sequence": guards.cluster_bootstrap_ci({s: float(np.mean(v)) for s, v in d["first_8"].items()}) if d["first_8"] else None,
            "bit16_first_count": [int(sum(img_first_16)), len(img_first_16)],
            "bit16_first_per_sequence": guards.cluster_bootstrap_ci({s: float(np.mean(v)) for s, v in d["first_16"].items()}) if d["first_16"] else None,
            "wrong_px_pct_of_first_4m": guards.cluster_bootstrap_ci({s: float(np.mean(v)) for s, v in d["err_first4"].items()}),
            "pp_lost_vs_best_model_3m": guards.cluster_bootstrap_ci({s: float(np.mean(v)) for s, v in d["lost3"].items()}),
            "verdicts_3m": d["verdicts3"],
            "sec_per_image": float(np.mean(d["sec"])),
        }
        c = res["results"][n]["corrected_first_per_sequence"]
        print(f"{n:14s} corrected first: {100 * img_first:5.1f}% per image, {100 * c['mean']:5.1f}% per sequence "
              f"({100 * c['ci_lo']:.1f} to {100 * c['ci_hi']:.1f})", flush=True)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(json.dumps(res, indent=1))
    print(f"wrote {out_p}")


if __name__ == "__main__":
    main()
