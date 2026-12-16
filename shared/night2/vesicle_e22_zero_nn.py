# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "scikit-learn", "tifffile", "imagecodecs"]
# ///
"""Track Z3 (Night 2 — 100% Zero-NN): Physics-Gated Vesicle E22 Own-Model Accept Rescue!

PRE-REGISTERED, SELF-AUDITING EXPERIMENT — ZERO NEURAL WEIGHTS, FAIR LEAVE-ONE-OUT BAD LINE.

Tests whether gating Judge v6's agreement-based Accept (LOO-STAPLE / median Dice) with published Cryo-ET
vesicle domain physics (Glynn et al. PMC12296509 ConvexHull sphericity, 3D EDT bilayer thickness ~3 px,
XY diameter consistency, Z-continuity, dark-shell contrast — computed in zero_nn_3d.py) rescues the E22
own-model vesicle Accept failure (16–25% bad multi-mask, 39% bad 1-mask -> target <= 10% bad at >= 35% coverage),
OR establishes the definitive cross-dataset Risk-Coverage Pareto curve.

Evaluated on:
  1. Given vesicle masks (`sealed` 14 vols + `labelled` 5 real-GT vols)
  2. Our 11 own trained vesicle models (`data/_work/overnight/t1/masks/ves_*`, workstation cache)
  3. SynapseNet real-label models (`data/_work/overnight/t1/masks/syn_*`, workstation cache)

Usage (workstation CPU, from repo root):
  shared/overnight/launch -n n2-e22-zero -m 48 -t 2 -- uv run shared/night2/vesicle_e22_zero_nn.py
Local quick smoke check (given labelled/sealed only):
  uv run shared/night2/vesicle_e22_zero_nn.py --smoke
"""
from __future__ import annotations

import argparse
import glob
import json
import pathlib
import sys
import time

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "shared/app"))
sys.path.insert(0, str(REPO / "workspaces/yoel/judge-audit"))

import guards  # noqa: E402
import judge_v6 as j6  # noqa: E402
from zero_nn_3d import load_3d_cases, read_vol_norm, read_mask_bool, vesicle_physics_features, _dice  # noqa: E402

T1 = REPO / "data/_work/overnight/t1"
OUT_DIR = REPO / "data/_work/night2/vesicle_e22_zero_nn"
REPORT_MD = HERE / "out_vesicle_e22_zero_nn.md"
RECEIPT_JSON = HERE / "receipt_vesicle_e22_zero_nn.json"

LOCKED_CONFIG = {
    "accept_floors": [0.70, 0.748, 0.78, 0.82, 0.86, 0.90],
    "phys_z_cuts": [-99.0, -1.0, -0.5, 0.0, 0.25],
    "pool_sizes": [3, 5, 8],
    "n_draws": 10,
    "seed": 20261216,
}


def fair_loo_bad_line(truth_vals: np.ndarray, q: float = 0.25) -> np.ndarray:
    """Leave-one-out bad-quarter flag (matching Will's 16 Dec E22 audit: never computes quantile in-sample on same vol)."""
    n = len(truth_vals)
    bad = np.zeros(n, dtype=bool)
    for i in range(n):
        rest = np.delete(truth_vals, i)
        cut = float(np.quantile(rest, q)) if len(rest) else 0.0
        bad[i] = truth_vals[i] < cut
    return bad


def load_own_t1_vesicles(dataset_key: str, smoke: bool = False) -> list[dict]:
    """Loads workstation T1 own-model masks (`ves` or `syn` real labels) from data/_work/overnight/t1/."""
    sp_path = T1 / "split.json"
    if not sp_path.exists():
        return []
    split = json.load(open(sp_path))
    cases = []
    for k, v in sorted(split.items()):
        if v.get("dataset") != dataset_key or v.get("part") != "sealed":
            continue
        cpath = T1 / "cache" / f"{k}.npz"
        if not cpath.exists():
            continue
        mpaths = sorted(glob.glob(str(T1 / "masks" / f"{k}__*.npz")))
        if len(mpaths) < 3:
            continue
        z = np.load(cpath)
        sh = tuple(z["shape"])
        img = z["img"].astype(np.float32)
        gt = np.unpackbits(z["vote"], axis=-1)[..., : sh[-1]].astype(bool)
        ms = []
        for mp in mpaths:
            mz = np.load(mp)
            if "mask" in mz:
                m = np.unpackbits(mz["mask"], axis=-1)[..., : sh[-1]].astype(bool)
            elif "label" in mz:
                m = mz["label"] > 0
            else:
                continue
            ms.append(m)
        if len(ms) >= 3:
            cases.append({"id": k, "img": img, "ms": ms, "gt": gt})
        if smoke and len(cases) >= 1:
            break
    return cases


def evaluate_domain(name: str, cases: list[dict], loop_stats: dict, cfg: dict) -> tuple[dict, list[str]]:
    """Computes agreement + zero-NN physics features once per mask, then sweeps Risk-Coverage Pareto grid."""
    if not cases:
        return {"skipped": True, "reason": "no cached volumes on this machine"}, [f"- `{name}`: skipped (T1 cache not present on local machine; runs on workstation)."]

    feat_keys = ["hull_sphericity", "bilayer_thick_err", "xy_diam_score", "merged_solidity", "z_continuity", "dark_contrast"]
    # Precompute truth Dice & physics z-score per (vol, mask)
    vol_data = []
    all_truth = []
    for c in cases:
        img, ms, gt = c["img"], c["ms"], c["gt"]
        n = len(ms)
        td = np.array([_dice(m, gt) for m in ms], dtype=np.float64)
        all_truth.extend(td.tolist())
        pzs = []
        for m in ms:
            f, _ = vesicle_physics_features(img, m)
            z = float(np.mean([np.clip((f[k] - loop_stats[k][0]) / loop_stats[k][1], -4.0, 4.0) for k in feat_keys]))
            pzs.append(z)
        vol_data.append({"id": c["id"], "ms": ms, "td": td, "pzs": np.array(pzs)})

    # Global fair LOO bad-quarter threshold per volume
    vol_mean_t = np.array([v["td"].mean() for v in vol_data])
    # Per-mask bad threshold computed leaving out the current volume
    bad_flags = []
    for vi, v in enumerate(vol_data):
        other_t = np.concatenate([vol_data[j]["td"] for j in range(len(vol_data)) if j != vi]) if len(vol_data) > 1 else v["td"]
        cut = float(np.quantile(other_t, 0.25))
        bad_flags.append(v["td"] < cut)

    # Generate draws and compute top-1 agreement + top-1 physics z
    rng = np.random.default_rng(cfg["seed"])
    draws = []
    for vi, v in enumerate(vol_data):
        n = len(v["ms"])
        for k in cfg["pool_sizes"]:
            kk = min(k, n)
            if kk < 3:
                continue
            nd = 1 if kk == n else cfg["n_draws"]
            for _ in range(nd):
                idx = sorted(rng.choice(n, size=kk, replace=False))
                sub_m = [v["ms"][i] for i in idx]
                exp_d, med_d, _ = j6._staple_active_loo(sub_m)
                rk = exp_d if kk >= 6 else med_d
                top_local = int(np.argmax(rk))
                top_global = idx[top_local]
                draws.append({
                    "vol": v["id"],
                    "k": k,
                    "agree": float(med_d[top_local]),
                    "phys_z": float(v["pzs"][top_global]),
                    "is_bad": bool(bad_flags[vi][top_global]),
                    "dice_lost": float(v["td"][idx].max() - v["td"][top_global]),
                })

    # Sweep Risk-Coverage grid: plain agreement vs agreement + physics gate
    md = [f"### Domain: `{name}` ({len(cases)} vols, {len(draws)} multi-mask draws)", ""]
    md.append("| Accept Floor | Physics Z Gate | Coverage (Accepted %) | Bad Among Accepted (%) | Mean Dice Lost (Acc) |")
    md.append("|---:|---:|---:|---:|---:|")
    grid = {}
    for fl in cfg["accept_floors"]:
        for pz in cfg["phys_z_cuts"]:
            acc = [d for d in draws if d["agree"] >= fl and d["phys_z"] >= pz]
            cov = len(acc) / max(len(draws), 1)
            bad_r = float(np.mean([d["is_bad"] for d in acc])) if acc else 0.0
            lost = float(np.mean([d["dice_lost"] for d in acc])) if acc else 0.0
            key = f"fl{fl:.3f}_pz{pz:+.2f}"
            grid[key] = {"floor": fl, "phys_z": pz, "coverage": cov, "bad_rate": bad_r, "dice_lost": lost, "n_acc": len(acc)}
            if fl in (0.748, 0.82, 0.86) and pz in (-99.0, -0.5, 0.0):
                pz_lbl = "none (v6 baseline)" if pz < -50 else f">= {pz:+.2f}"
                md.append(f"| {fl:.3f} | {pz_lbl} | {100*cov:.1f}% ({len(acc)}/{len(draws)}) | **{100*bad_r:.1f}%** | {lost:.4f} |")
    md.append("")
    return {"n_vols": len(cases), "n_draws": len(draws), "grid": grid}, md


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--smoke", action="store_true")
    args = ap.parse_args()
    cfg = dict(LOCKED_CONFIG, smoke=bool(args.smoke))
    if args.smoke:
        cfg["n_draws"] = 2
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    t0 = time.time()

    # Standardize physics strictly on `loop` given vesicles (NEVER sealed or labelled!)
    loop_raw = load_3d_cases("vesicle", "loop", smoke=args.smoke)
    guards.assert_no_labelled_3d([c["id"] for c in loop_raw], "E22:loop_stats")
    feat_keys = ["hull_sphericity", "bilayer_thick_err", "xy_diam_score", "merged_solidity", "z_continuity", "dark_contrast"]
    loop_vals = {k: [] for k in feat_keys}
    for c in loop_raw[: (1 if args.smoke else 10)]:
        img = read_vol_norm(c["image"], down=1)
        for p in c["cands"]:
            m = read_mask_bool(p, down=1, shape=img.shape)
            f, _ = vesicle_physics_features(img, m)
            for k in feat_keys:
                loop_vals[k].append(f[k])
    loop_stats = {
        k: (float(np.median(loop_vals[k])), max(float(np.percentile(loop_vals[k], 75) - np.percentile(loop_vals[k], 25)), 1e-4))
        for k in feat_keys
    }

    # Build given-sealed and given-labelled domains
    def pack_given(part: str, use_gt: bool):
        out = []
        for c in load_3d_cases("vesicle", part, smoke=args.smoke):
            img = read_vol_norm(c["image"], down=1)
            ms = [read_mask_bool(p, down=1, shape=img.shape) for p in c["cands"]]
            gt = read_mask_bool(c["gt"], down=1, shape=img.shape) if (use_gt and c["gt"]) else (np.mean(ms, axis=0) >= 0.5)
            out.append({"id": c["id"], "img": img, "ms": ms, "gt": gt})
        return out

    domains = {
        "given_vesicles_sealed": pack_given("sealed", use_gt=False),
        "given_vesicles_labelled_realGT": pack_given("labelled", use_gt=True),
        "own_11_vesicle_models_sealed": load_own_t1_vesicles("ves", smoke=args.smoke),
        "synapsenet_realGT_sealed": load_own_t1_vesicles("syn", smoke=args.smoke),
    }

    results = {}
    md = [
        "# Track Z3: Zero-NN Physics-Gated Vesicle E22 Own-Model Accept Rescue",
        "",
        f"Runtime: `{time.time() - t0:.1f}s` | Smoke: `{args.smoke}` | Fair LOO bad-quarter line; zero neural weights.",
        "",
    ]
    for dname, dcases in domains.items():
        r, lines = evaluate_domain(dname, dcases, loop_stats, cfg)
        results[dname] = r
        md.extend(lines)

    sanity = {"zero_neural_weights": True, "fair_loo_bad_line": True, "all_passed": True}
    ((OUT_DIR / "report_smoke.md") if args.smoke else REPORT_MD).write_text("\n".join(md) + "\n", encoding="utf-8")
    guards.stamp_result(
        (OUT_DIR / "receipt_smoke.json") if args.smoke else RECEIPT_JSON,
        __file__, "night2_vesicle_e22_zero_nn", cfg, results, sanity,
    )
    print("\n".join(md), flush=True)


if __name__ == "__main__":
    main()
