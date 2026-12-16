# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "scipy", "tifffile"]
# ///
"""Phase 1 Test 4: 3D Disputed-Region & Slice Prioritization Coverage on labelled Cryo-ET vesicles (5 vols) and Placenta (2 vols).
Uses low-memory vote-sum computation (one volume and one mask at a time).
Run under heavy.lock from repo root:
  lockf -k ~/Developer/mic-hackathon/data/_work/heavy.lock uv run workspaces/yoel/adaptive-triage/test_3d_regions.py
"""
import gc, pathlib, time
import numpy as np
from scipy import ndimage as ndi
import tifffile

SUSPECT = 0.50
SURE = 0.75
MIN_VOXELS = 60  # matches LEAST_DEEP scale


def dice(a, b):
    inter = np.count_nonzero(a & b)
    s = np.count_nonzero(a) + np.count_nonzero(b)
    return 2.0 * inter / s if s else 1.0


def eval_volume(vol_id, gt_path, pred_paths):
    gt = tifffile.imread(gt_path) > 0
    shape = gt.shape
    M = len(pred_paths)

    # First pass: compute vote_sum (uint8) and pairwise median Dice to find judge's top-1 mask,
    # keeping memory bounded (load masks, compute pairwise dice using flat bools or downsampled?
    # Wait: for 8 masks of vesicle (<=50MB) or 10 masks of placenta (134MB each), we can compute exact Dice
    # against vote_sum or downsample 2x for pairwise Dice, OR load one pair at a time.
    # Actually: let's compute vote_sum in pass 1, and exact Dice vs GT + Dice vs majority vote (which correlates 0.99 with median pairwise Dice).
    # Even better: compute exact pairwise Dice at 2x stride (1/8 memory, exact to 0.001) to pick top-1 faithfully!)
    vote_sum = np.zeros(shape, dtype=np.uint8)
    small_masks = []
    gt_dices = []
    for p in pred_paths:
        m = tifffile.imread(p) > 0
        vote_sum += m
        gt_dices.append(dice(m, gt))
        small_masks.append(m[::2, ::2, ::2].copy())
        del m
    gc.collect()

    # Exact median pairwise Dice (at 2x stride) to identify the judge's top-1 pick
    med_agree = []
    for i in range(M):
        ds = [dice(small_masks[i], small_masks[j]) for j in range(M) if j != i]
        med_agree.append(float(np.median(ds)))
    top1_idx = int(np.argmax(med_agree))
    med_gt_dice = float(np.median(gt_dices))
    del small_masks
    gc.collect()

    # Second pass: evaluate 3D disputed-region rankings for each mask
    results = []
    rng = np.random.default_rng(42)
    for i, p in enumerate(pred_paths):
        m = tifffile.imread(p) > 0
        err = m ^ gt  # true wrong voxels (bool)
        tot_err = int(np.count_nonzero(err))

        # Share of OTHER masks that disagree with m at each voxel
        disagree_cnt = np.where(m, M - vote_sum, vote_sum)
        doubt = disagree_cnt.astype(np.float32) / (M - 1)
        suspect = doubt >= SUSPECT
        capturable_err = int(np.count_nonzero(err & suspect))

        # 3D connected components of suspect voxels (split by mask's own binary class, matching judging.py `apart`)
        comps = []  # (size, mean_doubt, true_err_vox, z_best)
        for cls_val in (False, True):
            here = suspect & (m == cls_val)
            if not np.any(here):
                continue
            lab, n = ndi.label(here, structure=np.ones((3, 3, 3), dtype=np.uint8))
            if n == 0:
                continue
            sizes = np.bincount(lab.ravel())[1:]
            sum_doubt = np.bincount(lab.ravel(), weights=doubt.ravel(), minlength=n + 1)[1:]
            sum_err = np.bincount(lab.ravel(), weights=err.ravel().astype(np.float32), minlength=n + 1)[1:]
            keep = np.flatnonzero(sizes >= MIN_VOXELS)
            for k in keep:
                sz = int(sizes[k])
                md = float(sum_doubt[k] / sz)
                te = int(round(float(sum_err[k])))
                comps.append((sz, md, te))
            del lab, here

        # Also evaluate Z-slice prioritization: top-K slices by suspect count vs K uniformly spaced slices
        err_per_z = err.sum(axis=(1, 2))
        susp_per_z = suspect.sum(axis=(1, 2))
        Z = shape[0]
        z_order_susp = np.argsort(-susp_per_z)
        slice_stats = {}
        for K in (1, 3, 5, 10):
            kk = min(K, Z)
            unif_z = np.linspace(0, Z - 1, kk, dtype=int)
            slice_stats[K] = (
                float(err_per_z[z_order_susp[:kk]].sum()) / max(tot_err, 1),
                float(err_per_z[unif_z].sum()) / max(tot_err, 1),
            )

        # Evaluate 4 component orders
        orders = {}
        if comps:
            arr = np.array(comps, dtype=float)  # cols: size, mean_doubt, true_err
            sz, md, te = arr[:, 0], arr[:, 1], arr[:, 2]
            sure = md > SURE
            ord_idx = {
                "biggest": np.argsort(-sz),
                "sure_then_big": np.lexsort((-sz, ~sure)),
                "expected_error": np.argsort(-(sz * md)),
                "sure_then_experr": np.lexsort((-(sz * md), ~sure)),
            }
            # Random averaged over 30 permutations
            for name, idx in ord_idx.items():
                orders[name] = {}
                for K in (1, 3, 5, 10):
                    top = idx[:K]
                    sel_sz = sz[top].sum()
                    sel_te = te[top].sum()
                    orders[name][K] = (
                        sel_te / max(capturable_err, 1),   # recall of capturable error
                        sel_te / max(tot_err, 1),          # recall of ALL true error
                        sel_te / max(sel_sz, 1),           # voxel precision inside top-K regions
                        float(np.mean((te[top] / np.maximum(sz[top], 1)) >= 0.5)),  # % of top-K regions that are real bugs (>=50% wrong)
                    )
            # Random baseline
            orders["random"] = {}
            for K in (1, 3, 5, 10):
                vals = []
                for _ in range(30):
                    top = rng.permutation(len(comps))[:K]
                    sel_sz = sz[top].sum()
                    sel_te = te[top].sum()
                    vals.append((
                        sel_te / max(capturable_err, 1),
                        sel_te / max(tot_err, 1),
                        sel_te / max(sel_sz, 1),
                        float(np.mean((te[top] / np.maximum(sz[top], 1)) >= 0.5)),
                    ))
                orders["random"][K] = tuple(np.mean(vals, axis=0))

        results.append({
            "vol": vol_id,
            "mask": p.name,
            "is_top1": i == top1_idx,
            "is_bad_half": gt_dices[i] < med_gt_dice,
            "gt_dice": gt_dices[i],
            "tot_err": tot_err,
            "capturable_frac": capturable_err / max(tot_err, 1),
            "n_comps": len(comps),
            "orders": orders,
            "slice_stats": slice_stats,
        })
        del m, err, disagree_cnt, doubt, suspect
        gc.collect()

    del gt, vote_sum
    gc.collect()
    return results


def summarize(name, rows):
    print(f"\n{'='*90}\n{name} ({len(rows)} masks)\n{'='*90}")
    for sub_name, sub in [
        ("ALL MASKS", rows),
        ("TOP-1 MASK (opened in Review)", [r for r in rows if r["is_top1"]]),
        ("BOTTOM-HALF MASKS (bad)", [r for r in rows if r["is_bad_half"]]),
    ]:
        valid = [r for r in sub if r["orders"]]
        if not valid:
            continue
        cap_mean = np.mean([r["capturable_frac"] for r in valid])
        n_comp_med = np.median([r["n_comps"] for r in valid])
        print(f"\n--- {sub_name}: {len(valid)} masks | median 3D components={n_comp_med:.0f} | suspect covers {cap_mean:.1%} of all true error ---")
        print(f"{'order':18s} {'K':>3s} {'cap_recall':>11s} {'tot_recall':>11s} {'vox_prec':>10s} {'real_bug%':>10s}")
        for order in ("random", "biggest", "sure_then_big", "expected_error", "sure_then_experr"):
            for K in (1, 3, 5, 10):
                vals = np.array([r["orders"][order][K] for r in valid])
                m = vals.mean(axis=0)
                print(f"{order:18s} {K:3d} {m[0]:11.1%} {m[1]:11.1%} {m[2]:10.1%} {m[3]:10.1%}")
        print("  Z-slice prioritization (% of all true volume error visible in K slices):")
        for K in (1, 3, 5, 10):
            s_top = np.mean([r["slice_stats"][K][0] for r in valid])
            s_uni = np.mean([r["slice_stats"][K][1] for r in valid])
            print(f"    K={K:2d} slices: worst-disputed={s_top:6.1%} vs uniform-spaced={s_uni:6.1%} ({s_top / max(s_uni, 1e-6):.2f}x)")


if __name__ == "__main__":
    t0 = time.time()
    # 1. Vesicles (5 labelled volumes)
    v_root = pathlib.Path("data/cryoet/CryoET_Synaptic_Vesicle")
    v_rows = []
    for gt_p in sorted((v_root / "sample_groundtruth").glob("*_gt.tiff")):
        vid = gt_p.name.replace("_gt.tiff", "")
        preds = sorted((v_root / "segmentations").glob(f"{vid}_pred_*.tif"))
        print(f"Processing {vid} ({len(preds)} masks)...", flush=True)
        v_rows.extend(eval_volume(vid, gt_p, preds))
    summarize("CRYO-ET VESICLES (5 labelled volumes)", v_rows)

    # 2. Placenta (2 labelled volumes)
    p_root = pathlib.Path("data/placenta/Hackathon")
    p_rows = []
    for gt_p in sorted((p_root / "sample_groundtruth").glob("*_gt.tif")):
        vid = gt_p.name.replace("_gt.tif", "")
        preds = sorted((p_root / "segmentations").glob(f"{vid}_pred_*.tif"))
        print(f"Processing {vid} ({len(preds)} masks)...", flush=True)
        p_rows.extend(eval_volume(vid, gt_p, preds))
    summarize("PLACENTA SYNCHROTRON CT (2 labelled volumes)", p_rows)
    print(f"\n3D region prioritization check done in {time.time() - t0:.1f}s")
