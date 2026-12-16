# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "tifffile", "imagecodecs"]
# ///
"""Real numbers behind the demos on the explorer's Explain tab. Writes shared/explorer/web/results/explain.json.

spot:  the 396 given lamella model masks (132 dev images x 3 models): agreement with the other two models, and true pixel
       accuracy against the corrected mask. Same definitions as workspaces/yoel/pillar-combos/given_models_check.py (imported).
order: the 8 given masks of vesicle tomogram CryoET008 with four label-free scores and the true Dice
       (read from workspaces/will/pick-best/pick_best_CryoET008.csv, nothing recomputed).
Run from the repo root: uv run workspaces/will/explain-figs/make_explain_data.py   (10 s; reads label files only, no holdout)."""
import csv, json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / "workspaces/yoel/pillar-combos"))
from combos import DEV, MODELS, auroc, load  # noqa: E402

if __name__ == "__main__":
    with ProcessPoolExecutor(8) as ex:
        Z = list(ex.map(load, DEV))
    acc = np.array([z[0] for z in Z]).ravel(); ag = np.array([z[1] for z in Z]).ravel()
    cut = float(np.quantile(acc, .25)); bad = acc < cut
    spot = {"auroc": round(float(auroc(ag, bad)), 3), "bad_below": round(cut, 5), "n_images": len(DEV),
            "masks": [[round(float(a), 5), round(float(q), 5), int(b)] for a, q, b in zip(ag, acc, bad)]}
    rows = list(csv.DictReader(open(R / "workspaces/will/pick-best/pick_best_CryoET008.csv")))
    order = {"volume": "CryoET008", "methods": ["agreement", "vote", "reference", "one_mask"],
             "masks": [{"name": r["mask"].split("_", 1)[1], **{k: round(float(r[k]), 4) for k in ("agreement", "vote", "reference", "one_mask", "true_dice")}} for r in rows]}
    out = R / "shared/explorer/web/results/explain.json"
    out.write_text(json.dumps({"spot": spot, "order": order}, separators=(",", ":")) + "\n")
    print("auroc", spot["auroc"], "bad below", spot["bad_below"], "masks", len(acc), "bad", int(bad.sum()), "->", out.relative_to(R))
