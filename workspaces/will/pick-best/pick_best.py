# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "pandas", "tifffile", "imagecodecs", "scikit-learn", "scikit-image", "torch"]
# ///
"""One random vesicle tomogram: which of its 8 given masks is best? Five label-free workflows, then the true answer as a check.

usage (repo root): uv run workspaces/will/pick-best/pick_best.py [CASE]     -> pick_best_<CASE>.csv beside this file
With no CASE, one of the 5 tomograms that have a true answer is drawn at random (so the picks can be checked).
Nothing is tuned here: every workflow is an existing team method, called unchanged.

  agreement  median Dice with the other 7 masks                      (judge v5's rule for 3 or more 3D masks)
  vote       Dice with the vote of the other 7                       (overnight techniques.agree_vote)
  bounds     Dice with the stand-in truth built from the nesting of the 8 masks (sweep-vesicles/pseudo.py)
  reference  Dice with our own trained 2D U-Net, one mask at a time  (dayrun/reference; never trained on the labelled tomograms)
  one_mask   judge v5 given each mask alone: average of the one-mask checks (shape and image fit)
"""
import secrets, sys, time
from pathlib import Path
import numpy as np, pandas as pd, tifffile
from scipy.stats import spearmanr

R = Path(__file__).resolve().parents[3]
for p in ("workspaces/will/overnight", "workspaces/will/overnight/judge", "workspaces/will/sweep-vesicles", "workspaces/will/dayrun/reference"):
    sys.path.insert(0, str(R / p))
import techniques as T                                   # noqa: E402
from overnight_judge import overnight_judge              # noqa: E402
from pseudo import pseudo_truth                          # noqa: E402
from reference_check import ref_agree                    # noqa: E402

D = R / "data/cryoet/CryoET_Synaptic_Vesicle"
LABELLED = ["CryoET008", "CryoET020", "CryoET024", "CryoET030", "CryoET042"]
dice = lambda a, b: float(2 * (a & b).sum() / (a.sum() + b.sum()))

if __name__ == "__main__":
    case = sys.argv[1] if len(sys.argv) > 1 else LABELLED[secrets.randbelow(len(LABELLED))]
    img = tifffile.imread(D / "image" / f"{case}.tiff")
    files = sorted((D / "segmentations").glob(f"{case}_pred_*"))
    files = [files[i] for i in np.random.default_rng().permutation(len(files))]      # slot order carries no information
    B = [tifffile.imread(f) > 0 for f in files]; U8 = [b.astype(np.uint8) for b in B]
    print(f"{case}: image {img.shape}, {len(B)} masks", flush=True)

    S, secs = {}, {}
    def run(name, fn):
        t0 = time.time(); S[name] = fn(); secs[name] = time.time() - t0; print(f"  {name}: {secs[name]:.0f} s", flush=True)
    others = lambda i: [m for j, m in enumerate(U8) if j != i]
    run("agreement", lambda: [T.agree_median(img, U8[i], {}, others(i), [1])["value"] for i in range(len(U8))])
    run("vote", lambda: [T.agree_vote(img, U8[i], {}, others(i), [1], True)["value"] for i in range(len(U8))])
    run("bounds", lambda: (lambda pt: [dice(b, pt) for b in B])(pseudo_truth(np.array(B), "bounds")))
    ctx = {}
    run("reference", lambda: [ref_agree(img, b, ctx, object="vesicle")["value"] for b in B])
    run("one_mask", lambda: [overnight_judge(img, [m], "vesicle")["masks"][0]["rank_score"] for m in U8])

    t = pd.DataFrame(S); t.insert(0, "mask", [f.stem for f in files]); t.insert(1, "size_voxels", [int(b.sum()) for b in B])
    gt_file = D / "sample_groundtruth" / f"{case}_gt.tiff"
    if gt_file.exists():                                  # the true answer: only to check the picks, after every score is fixed
        gt = tifffile.imread(gt_file) > 0; t["true_dice"] = [dice(b, gt) for b in B]
    t = t.sort_values("true_dice" if "true_dice" in t else "agreement", ascending=False).reset_index(drop=True)
    t.to_csv(Path(__file__).with_name(f"pick_best_{case}.csv"), index=False)
    print(t.round(3).to_string(index=False))
    print(f"\n{'workflow':10s} {'its pick':22s} {'true Dice':>9s} {'lost':>6s} {'order':>6s} {'secs':>5s}")
    for k in S:
        pick = t.loc[t[k].idxmax()]
        if "true_dice" in t:
            print(f"{k:10s} {pick['mask']:22s} {pick.true_dice:9.3f} {t.true_dice.max() - pick.true_dice:6.3f} {spearmanr(t[k], t.true_dice).statistic:+6.2f} {secs[k]:5.0f}")
        else:
            print(f"{k:10s} {pick['mask']:22s} {'':>9s} {'':>6s} {'':>6s} {secs[k]:5.0f}")
    if "true_dice" in t:
        print(f"truly best: {t["mask"][0]} ({t.true_dice[0]:.3f}); a random pick averages {t.true_dice.mean():.3f}; worst {t.true_dice.min():.3f}")
