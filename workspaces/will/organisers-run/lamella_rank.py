# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "scipy", "tifffile", "imagecodecs"]
# ///
"""Run judge v7 on a lamella folder in the organisers' layout, for images we have never seen. No answers are needed or opened.

usage: uv run workspaces/will/organisers-run/lamella_rank.py FOLDER [--out lamella_ranking.csv]

FOLDER holds `data.csv` (columns `image_id, image, label_A, label_B, ...`, paths relative to FOLDER), as in Zenodo 24786597.
`key.csv` is never opened, and nothing of ours is needed beside the judge: no split file, no model file, no network.

It writes one row per image:
  image_id, pick, order, score_A, score_B, ..., quality_A, quality_B, ..., problem
`pick` is the slot the judge puts first (its guess for the corrected mask), `order` is all slots best first (for example `C>A>D>B`),
`score_X` is the judge's place for slot X as a number (higher is better; it only orders the masks of one image).
`quality_X` is the judge's estimate, 0 to 1, that the mask in slot X is good (under 0.4% wrong pixels). It can be compared between
images. It moves in steps, as it is read off the masks we tested, and it was set on model masks, not on corrected ones.
An image that cannot be read or judged gets a row with `problem` filled in, and the run goes on.
"""
import argparse
import csv
import pathlib
import sys
import time

import numpy as np
import tifffile

REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "shared/app"))
from mask_inbox.judge.v7 import judge  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("folder", type=pathlib.Path)
    ap.add_argument("--out", type=pathlib.Path, default=pathlib.Path("lamella_ranking.csv"))
    a = ap.parse_args()
    with open(a.folder / "data.csv", newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        sys.exit("data.csv has no rows.")
    slots = [c[len("label_"):] for c in rows[0] if c.startswith("label_")]
    t0, bad = time.time(), 0
    with open(a.out, "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["image_id", "pick", "order", *[f"score_{s}" for s in slots], *[f"quality_{s}" for s in slots], "problem"])
        for n, r in enumerate(rows, 1):
            try:
                have = [s for s in slots if (r.get(f"label_{s}") or "").strip()]
                image = tifffile.imread(a.folder / r["image"])
                masks = [tifffile.imread(a.folder / r[f"label_{s}"]) for s in have]
                out = judge(image, masks, "lamella")["masks"]
                score = dict(zip(have, (float(m["rank_score"]) for m in out)))
                q = {s: "" if m.get("quality") is None else repr(float(m["quality"])) for s, m in zip(have, out)}
                order = sorted(have, key=lambda s: -score[s])  # the sort keeps the table's order for equal scores
                w.writerow([r["image_id"], order[0], ">".join(order), *[repr(score[s]) if s in score else "" for s in slots], *[q.get(s, "") for s in slots], ""])
            except Exception as e:  # one unreadable image must not end a run on a set we cannot see
                bad += 1
                w.writerow([r.get("image_id", ""), "", "", *[""] * (2 * len(slots)), f"{type(e).__name__}: {e}"[:200]])
            fh.flush()
            if n % 20 == 0 or n == len(rows):
                print(f"{n}/{len(rows)} images, {time.time() - t0:.0f} s", flush=True)
    print(f"wrote {a.out}: {len(rows) - bad} judged, {bad} with a problem")


if __name__ == "__main__":
    main()
