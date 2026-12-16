# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "pandas", "scipy", "tifffile", "imagecodecs"]
# ///
"""Every saved label-free method on the 8 given masks of the 5 labelled vesicle tomograms, side by side, grouped by what it needs.

usage (repo root): uv run workspaces/will/pick-best/compare_methods.py [CASE]   -> compare_methods.csv beside this file (CASE: default CryoET008)
Nothing is computed or tuned here except the true Dice: scores are read from
  pick_best_<CASE>.csv                                   the five workflows of pick_best.py
  ../sweep-vesicles/results/gt_rows.csv                  the 15 Dec sweep: 30 signals, ridge combinations, CNN error predictor
  data/_work/dayrun/{base,e1/*,e2,e3}/<CASE>.json        the 16 Dec day run: overnight one-mask checks, SAM2, micro-sam, DINOv2, our model ensemble
Groups (what a method compares the mask with):
  other masks   a difference from the other given masks (needs several masks)
  reference     a difference from another mask made from the image: a trained model, SAM segments, a dark-sheet detector (works with one mask)
  no difference the mask alone, or how well the mask fits the image; nothing to differ from (works with one mask)
"""
import glob, json, sys
from pathlib import Path
import numpy as np, pandas as pd, tifffile

H = Path(__file__).resolve().parent; R = H.parents[2]
D = R / "data/cryoet/CryoET_Synaptic_Vesicle"; DW = R / "data/_work/dayrun"
CASES = ["CryoET008", "CryoET020", "CryoET024", "CryoET030", "CryoET042"]
OTHERS = "other masks"; REF = "reference"; NODIFF_MASK = "no difference: mask alone"; NODIFF_IMG = "no difference: mask + image"
GROUP = {  # pick_best.py
    "agreement": OTHERS, "vote": OTHERS, "bounds": OTHERS, "reference": REF, "one_mask": NODIFF_IMG,
    # 15 Dec sweep (features.py)
    "agree_mean_dice": OTHERS, "agree_max_dice": OTHERS, "agree_soft_dice_vote": OTHERS, "agree_vote_precision": OTHERS,
    "agree_vote_recall": OTHERS, "agree_bounds": OTHERS, "combo_all": OTHERS,
    "shape_ncomp_dev": OTHERS, "shape_thickness_dev": OTHERS, "shape_size_outlier": OTHERS,      # against the median of the 8 masks
    "img_sheet_dice": REF, "img_sheet_recall": REF,                                               # against a dark-sheet map of the image
    "shape_speck_frac": NODIFF_MASK, "shape_ring_closure": NODIFF_MASK, "shape_euler_shell": NODIFF_MASK, "shape_lumen_frac": NODIFF_MASK,
    "shape_radius_spread": NODIFF_MASK, "shape_sphericity": NODIFF_MASK, "shape_size_cv": NODIFF_MASK, "shape_thickness_cv": NODIFF_MASK,
    "z_slice_dice": NODIFF_MASK, "z_area_smooth": NODIFF_MASK, "z_end_taper": NODIFF_MASK,
    "img_dark": NODIFF_IMG, "img_contrast_band": NODIFF_IMG, "img_auc_band": NODIFF_IMG, "img_lumen_contrast": NODIFF_IMG, "img_sheet_mean": NODIFF_IMG,
    "img_edge": NODIFF_IMG, "img_logreg_ll": NODIFF_IMG, "cnn_dice_hat": NODIFF_IMG, "combo_image_only": NODIFF_IMG,
    # day run
    "fit_fisher": NODIFF_IMG, "fit_tex": NODIFF_IMG, "fit_edge": NODIFF_IMG, "fit_self": NODIFF_IMG, "cond_dark": NODIFF_IMG,
    "shape_frag": NODIFF_MASK, "shape_zjump": NODIFF_MASK,
    "e3_ens_dice": REF, "e3_ens_soft": REF, "e3_ens_med": REF, "e3_ens_unc": NODIFF_IMG,          # ens_unc: how unsure our models are under the mask
    "e2_s2_probe": NODIFF_IMG, "e2_s2_fisher": NODIFF_IMG, "e2_dino_probe": NODIFF_IMG, "e2_dino_fisher": NODIFF_IMG,
    **{f"{m}_{k}": REF for m in ("sam2", "microsam_lo") for k in ("prm_iou", "amg_pur", "amg_bf")},   # micro-sam's first try kept no segments: left out
}
dice = lambda a, b: float(2 * (a & b).sum() / (a.sum() + b.sum()))


def table(case):
    """one row per given mask: true Dice and every saved score (higher = better mask)"""
    gt = tifffile.imread(D / "sample_groundtruth" / f"{case}_gt.tiff") > 0
    t = pd.DataFrame([dict(mask=f.stem, true_dice=dice(tifffile.imread(f) > 0, gt)) for f in sorted((D / "segmentations").glob(f"{case}_pred_*"))]).set_index("mask")
    p = H / f"pick_best_{case}.csv"
    if p.exists():
        t = t.join(pd.read_csv(p).set_index("mask")[["agreement", "vote", "bounds", "reference", "one_mask"]])
    g = pd.read_csv(H.parent / "sweep-vesicles/results/gt_rows.csv").query("case == @case")      # slots are shuffled there: match on the true Dice
    ix = [t.index[np.argmin(np.abs(t.true_dice.values - d))] for d in g.dice_true]
    assert len(set(ix)) == len(t) and np.allclose(t.true_dice[ix].values, g.dice_true.values, atol=1e-9), case
    t = t.join(g.assign(mask=ix).set_index("mask")[[c for c in g.columns if c in GROUP]])
    key = lambda k: f"{case}_pred_{k.split('given_')[1]}"
    for f in [DW / "base" / f"{case}.json", *sorted(DW.glob(f"e1/*/{case}.json")), DW / "e2" / f"{case}.json", DW / "e3" / f"{case}.json"]:
        j = json.load(open(f)); exp = f.parent.name
        rows = j if exp == "base" else {k: v for k, v in j["masks"].items() if "given_" in k}
        pre = "" if exp == "base" else exp + "_"
        x = pd.DataFrame({key(k): {pre + n: v for n, v in r.items() if pre + n in GROUP} for k, r in rows.items()}).T.astype(float)
        t = t.join(x)
    return t


if __name__ == "__main__":
    case = sys.argv[1] if len(sys.argv) > 1 else "CryoET008"
    T = {c: table(c) for c in CASES}
    rows = []
    for m in [c for c in T[case].columns if c != "true_dice"]:
        r = dict(method=m, group=GROUP[m])
        per = {}
        for c, t in T.items():
            if m not in t or t[m].isna().any(): continue
            pick = t[m].idxmax()
            per[c] = (t[m].rank().corr(t.true_dice.rank()), t.true_dice.max() - t.true_dice[pick], pick)
        if case in per:
            r.update(pick=per[case][2].split("_", 1)[1], pick_dice=T[case].true_dice[per[case][2]], lost=per[case][1], order=per[case][0])
        r.update(volumes=len(per), order_mean=np.mean([v[0] for v in per.values()]), order_min=min(v[0] for v in per.values()),
                 lost_mean=np.mean([v[1] for v in per.values()]), best_found=sum(v[1] < 1e-12 for v in per.values()))
        rows.append(r)
    O = pd.DataFrame(rows); O["g"] = O.group.map({OTHERS: 0, REF: 1, NODIFF_IMG: 2, NODIFF_MASK: 3})
    O = O.sort_values(["g", "order_mean"], ascending=[True, False]).drop(columns="g")
    O.to_csv(H / "compare_methods.csv", index=False)
    t = T[case]
    print(f"{case}: best {t.true_dice.idxmax()} {t.true_dice.max():.3f}, random pick {t.true_dice.mean():.3f}, worst {t.true_dice.min():.3f}; "
          f"random pick loses {np.mean([x.true_dice.max() - x.true_dice.mean() for x in T.values()]):.3f} on average over the 5 volumes\n")
    pd.set_option("display.width", 250)
    for g, x in O.groupby("group", sort=False):
        print(f"== {g} ({len(x)} methods)"); print(x.drop(columns="group").round(3).to_string(index=False)); print()
