# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "torch", "scipy", "tifffile", "imagecodecs"]
# ///
"""Objective 4A (Night 2): Closed-Loop Active Retraining Proof on Lamella (5-Fold Sequence-Grouped CV).

PRE-REGISTERED, SELF-AUDITING EXPERIMENT — DO NOT SHRINK MODEL, CUT STEPS, OR MODIFY CONFIG.

Proves whether fine-tuning a realistic lab segmentation model on ONLY K = 3, 5, 10 images prioritized
100% label-free by MaskCheck cuts held-out segmentation error significantly faster than Random or Arrival
order — including our app's exact quick A/B patch-corrected masks (fixing only top-3 flagged regions >= 60 px)!

Strictly paired protocol (inside each fold f in 0..4 and seed s in 0..2):
  1. Never touches the 37 locked lamella holdout images (hard-asserted via guards.py).
  2. Splits the 4 training folds' sequences into Initial Seed Set (INIT_SEQS=6 sequences) + Unlabeled Stream.
  3. Trains ONE base U-Net M0 (base=32, 1500 steps) on Initial Seed Set; freezes exact base_state snapshot.
  4. Runs M0 on every image in the Unlabeled Stream and scores each prediction 100% LABEL-FREE using
     Judge v6's 1-mask physics+edge score (zero ground truth, zero external weights!).
  5. For each budget K in (3, 5, 10), fine-tunes from the EXACT SAME base_state (600 steps, AdamW lr=5e-4,
     1:1 mix of initial seed set + newly reviewed K images) under 6 paired strategies:
       - random            : random K stream images (averaged over 3 draws per seed)
       - arrival           : first K stream images in chronological sequence order
       - mc_worst_1m       : lowest Judge v6 1-mask score (worst-first, label-free)
       - mc_diverse_1m     : worst-per-scene using unsupervised thumbnail cosine clustering (ALIKE=0.85)
       - mc_diverse_patch  : SAME mc_diverse_1m images, but expert ONLY fixes top-3 flagged error components
                             (>= 60 px) inside the predicted mask (app-native ~15s quick-fix loop!)
       - oracle            : true worst K stream images by hidden pixel error (sanity upper bound)
  6. Scores every fine-tuned model on untouched validation fold f (mean pixel error, worst-decile error,
     macro-IoU on foreground classes 1..4) and writes resumable per-run JSON + SHA-256 audit receipt.

Usage (workstation GPU, from repo root):
  shared/overnight/launch -n n2-cl-lam -m 32 -t 3 -g 24 -- uv run workspaces/yoel/night2/closed_loop_lamella.py
Local quick smoke check (CPU/MPS, 1 fold, tiny steps — marked smoke=True in receipt):
  uv run workspaces/yoel/night2/closed_loop_lamella.py --smoke
"""
from __future__ import annotations

import argparse
import copy
import csv
import json
import os
import pathlib
import sys
import time
from collections import defaultdict

import numpy as np
import scipy.ndimage as ndi
import tifffile
import torch
import torch.nn as nn
import torch.nn.functional as F

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "shared/app"))
sys.path.insert(0, str(REPO / "workspaces/yoel/judge-audit"))
sys.path.insert(0, str(REPO / "workspaces/will/overnight/track1"))

import guards  # noqa: E402
import judge_v6 as j6  # noqa: E402
from train3d import UNet  # noqa: E402

SWEEP_CACHE = REPO / "data/_work/sweep_lamella"
RAW_FIBSEM = REPO / "data/fibsem"
OUT_DIR = REPO / "data/_work/night2/closed_loop_lamella"
REPORT_MD = HERE / "out_closed_loop_lamella.md"
RECEIPT_JSON = HERE / "receipt_closed_loop_lamella.json"

# LOCKED PRE-REGISTERED HYPERPARAMETERS (audit_night2.py verifies these!)
LOCKED_CONFIG = {
    "base_channels": 32,
    "pools": [2, 2, 2, 2],
    "base_steps": 1500,
    "ft_steps": 600,
    "batch_size": 12,
    "crop": 256,
    "base_lr": 2e-3,
    "ft_lr": 5e-4,
    "init_seqs": 6,
    "budgets": [3, 5, 10],
    "seeds": [0, 1, 2],
    "folds": [0, 1, 2, 3, 4],
    "random_draws": 3,
    "scene_alike_r": 0.85,
    "patch_min_px": 60,
    "patch_top_k": 3,
}


def _perm(img_id: str) -> np.ndarray:
    return np.random.default_rng(int(img_id[4:]) * 7919 + 13).permutation(4)


def load_dev_lamella(only_ids: list[str] | None = None) -> dict[str, tuple[np.ndarray, np.ndarray, int, np.ndarray]]:
    """Loads dev-only lamella (img_512x768 float32 [0,1], proofread_512x768 int64, bits, thumb_64x48)."""
    fold_map = guards.lamella_fold_map()
    ids = sorted(only_ids) if only_ids is not None else sorted(fold_map.keys())
    guards.assert_no_holdout(ids, "closed_loop_lamella:load")

    key = {r["image_id"]: r for r in csv.DictReader(open(RAW_FIBSEM / "key.csv"))}
    rows = {r["image_id"]: r for r in csv.DictReader(open(RAW_FIBSEM / "data.csv"))}
    out = {}
    for i in ids:
        cpath = SWEEP_CACHE / f"{i}.npz"
        if cpath.exists():
            z = np.load(cpath)
            roles = np.array([key[i][s] for s in "ABCD"])[_perm(i)]
            p = int(np.flatnonzero(roles == "proofread")[0])
            img = z["img"].astype(np.float32)
            lab = z["L"][:, p].reshape(512, 768).astype(np.int64)
            bits = int(z["bits"])
        else:
            raw = tifffile.imread(RAW_FIBSEM / rows[i]["image"])
            if raw.ndim == 3:
                raw = raw[..., 0]
            bits = 16 if (raw.dtype == np.uint16 or float(raw.max()) > 255.0) else 8
            raw_f = raw.astype(np.float32)
            h, w = (raw_f.shape[0] // 2) * 2, (raw_f.shape[1] // 2) * 2
            im_h = raw_f[:h, :w].reshape(h // 2, 2, w // 2, 2).mean((1, 3))
            lo, hi = np.percentile(im_h, [1, 99])
            img = np.clip((im_h - lo) / max(hi - lo, 1e-6), 0.0, 1.0).astype(np.float32)
            slot = {key[i][s]: s for s in "ABCD"}["proofread"]
            lab_full = tifffile.imread(RAW_FIBSEM / rows[i][f"label_{slot}"])
            if lab_full.ndim == 3:
                lab_full = lab_full[..., 0]
            lab = lab_full[:h:2, :w:2].astype(np.int64)
        # Unsupervised 48x64 thumbnail for scene grouping (zero labels!)
        th = img.reshape(48, img.shape[0] // 48 if img.shape[0] % 48 == 0 else 1, -1).mean(1) if False else ndi.zoom(img, (48 / img.shape[0], 64 / img.shape[1]), order=1).ravel().astype(np.float32)
        th = (th - th.mean()) / (th.std() + 1e-6)
        out[i] = (img, lab, bits, th)
    return out


def make_net(base: int, pools: list[int], device: torch.device) -> nn.Module:
    net = UNet(2, base, pools).to(device)
    net.out = nn.Conv2d(base, 5, 1).to(device)
    return net


def sample_batch(items: list[tuple[np.ndarray, np.ndarray]], rng: np.random.Generator, bs: int, crop: int, device: torch.device):
    X, Y = [], []
    for _ in range(bs):
        img, lab = items[rng.integers(len(items))]
        h, w = img.shape
        c = min(crop, h, w)
        y0, x0 = int(rng.integers(h - c + 1)), int(rng.integers(w - c + 1))
        a = img[y0 : y0 + c, x0 : x0 + c].copy()
        b = lab[y0 : y0 + c, x0 : x0 + c].copy()
        if rng.random() < 0.5:
            a, b = a[:, ::-1].copy(), b[:, ::-1].copy()
        a = np.clip(a * rng.uniform(0.8, 1.2) + rng.uniform(-0.1, 0.1) + rng.normal(0, 0.02, a.shape), 0.0, 1.0).astype(np.float32)
        X.append(a)
        Y.append(b)
    return torch.from_numpy(np.stack(X))[:, None].to(device), torch.from_numpy(np.stack(Y)).to(device)


def train_model(
    net: nn.Module,
    init_items: list[tuple[np.ndarray, np.ndarray]],
    new_items: list[tuple[np.ndarray, np.ndarray]] | None,
    steps: int,
    lr: float,
    bs: int,
    crop: int,
    seed: int,
    device: torch.device,
) -> tuple[float, float, float]:
    rng = np.random.default_rng(seed)
    torch.manual_seed(seed)
    opt = torch.optim.AdamW(net.parameters(), lr=lr, weight_decay=1e-4)
    sch = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=lr, total_steps=max(steps, 2))
    use_amp = device.type == "cuda"
    net.train()
    losses = []
    first_grad = 0.0
    for st in range(steps):
        if new_items:
            bs_new = bs // 2
            bs_old = bs - bs_new
            x1, y1 = sample_batch(init_items, rng, bs_old, crop, device)
            x2, y2 = sample_batch(new_items, rng, bs_new, crop, device)
            x, y = torch.cat([x1, x2], 0), torch.cat([y1, y2], 0)
        else:
            x, y = sample_batch(init_items, rng, bs, crop, device)
        opt.zero_grad(set_to_none=True)
        if use_amp:
            with torch.autocast("cuda", torch.bfloat16):
                lo = F.cross_entropy(net(x).float(), y)
        else:
            lo = F.cross_entropy(net(x), y)
        lo.backward()
        if st == 0:
            gn = sum(float(p.grad.detach().norm().item() ** 2) for p in net.parameters() if p.grad is not None) ** 0.5
            first_grad = gn
        opt.step()
        sch.step()
        losses.append(float(lo.item()))
    n_win = max(1, min(25, len(losses) // 5))
    return float(np.mean(losses[:n_win])), float(np.mean(losses[-n_win:])), first_grad


@torch.no_grad()
def predict_all(net: nn.Module, data: dict, ids: list[str], device: torch.device) -> tuple[dict[str, np.ndarray], dict[str, np.ndarray]]:
    net.eval()
    preds, entropies = {}, {}
    use_amp = device.type == "cuda"
    for i in ids:
        img = data[i][0]
        x = torch.from_numpy(np.ascontiguousarray(img))[None, None].to(device)
        if use_amp:
            with torch.autocast("cuda", torch.bfloat16):
                lg = net(x).float()
        else:
            lg = net(x)
        probs = F.softmax(lg, dim=1)[0]
        pred = probs.argmax(0).cpu().numpy().astype(np.uint8)
        # Predictive entropy as a free auxiliary localization map for patch-correction simulation
        ent = (-(probs * torch.log(probs.clamp_min(1e-7))).sum(0) / np.log(5.0)).cpu().numpy().astype(np.float32)
        preds[i] = pred
        entropies[i] = ent
    return preds, entropies


def eval_predictions(preds: dict[str, np.ndarray], data: dict, val_ids: list[str], seq_map: dict[str, str]) -> dict:
    per_img_err, per_img_miou = {}, {}
    per_seq_errs = defaultdict(list)
    for i in val_ids:
        pred = preds[i]
        gt = data[i][1]
        err = float((pred != gt).mean())
        per_img_err[i] = err
        per_seq_errs[seq_map[i]].append(err)
        ious = []
        for c in (1, 2, 3, 4):
            p_c, g_c = (pred == c), (gt == c)
            u = int((p_c | g_c).sum())
            if u > 0:
                ious.append(int((p_c & g_c).sum()) / u)
        per_img_miou[i] = float(np.mean(ious)) if ious else 1.0
    seq_means = {s: float(np.mean(v)) for s, v in per_seq_errs.items()}
    seq_arr = np.array(list(seq_means.values()))
    return {
        "img_err": float(np.mean(list(per_img_err.values()))),
        "seq_err": float(seq_arr.mean()),
        "worst_decile_seq_err": float(np.percentile(seq_arr, 90)),
        "fg_miou": float(np.mean(list(per_img_miou.values()))),
        "per_seq_err": seq_means,
    }


def score_stream_maskcheck_1m(data: dict, preds: dict[str, np.ndarray], stream_ids: list[str]) -> dict[str, float]:
    """100% label-free MaskCheck 1-mask quality score (Judge v6 physics+edge, zero weights, zero GT)."""
    scores = {}
    for i in stream_ids:
        img = data[i][0]
        pred = preds[i]
        res = j6._few_lamella(img, [pred], use_models=False)
        scores[i] = float(res["masks"][0]["rank_score"])
    return scores


def cluster_scenes_unsupervised(data: dict, stream_ids: list[str], r_thresh: float = 0.85) -> dict[str, int]:
    """Unsupervised thumbnail Pearson correlation connected components (zero labels, exact app/split rule)."""
    n = len(stream_ids)
    T = np.stack([data[i][3] for i in stream_ids], axis=0)  # already z-scored
    corr = (T @ T.T) / T.shape[1]
    parent = list(range(n))

    def find(a: int) -> int:
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    for a in range(n):
        for b in range(a + 1, n):
            if corr[a, b] >= r_thresh:
                ra, rb = find(a), find(b)
                if ra != rb:
                    parent[rb] = ra
    roots = {}
    out = {}
    for idx, img_id in enumerate(stream_ids):
        r = find(idx)
        if r not in roots:
            roots[r] = len(roots)
        out[img_id] = roots[r]
    return out


def select_diverse_worst(stream_ids: list[str], scores: dict[str, float], scenes: dict[str, int], k: int) -> list[str]:
    """Pick worst-scoring image per distinct unsupervised scene first, then next-worst round-robin."""
    by_scene = defaultdict(list)
    for i in sorted(stream_ids, key=lambda x: (scores[x], x)):
        by_scene[scenes[i]].append(i)
    picked = []
    used = set()
    # Round-robin across scenes ordered by each scene's worst remaining score
    while len(picked) < k:
        avail = [sc for sc, items in by_scene.items() if any(x not in used for x in items)]
        if not avail:
            break
        avail.sort(key=lambda sc: min(scores[x] for x in by_scene[sc] if x not in used))
        for sc in avail:
            if len(picked) >= k:
                break
            nxt = next(x for x in by_scene[sc] if x not in used)
            picked.append(nxt)
            used.add(nxt)
    return picked[:k]


def make_patch_corrected_mask(pred: np.ndarray, gt: np.ndarray, ent: np.ndarray, top_k: int = 3, min_px: int = 60) -> np.ndarray:
    """App-native quick-fix correction: expert ONLY fixes the top-K flagged error blobs (>= min_px)
    located by physics violations (loose pieces/holes) + high-entropy border regions (zero GT used to propose!).
    Inside each flagged blob that actually contains an error, replace with the expert's answer (gt)."""
    corrected = pred.copy()
    # Label-free proposal map: loose lamella/Pt pieces + non-crack holes + top-5% entropy regions
    lam = pred == 2
    lab_l, n_l = ndi.label(lam)
    loose = np.zeros_like(lam)
    if n_l > 1:
        sizes = np.bincount(lab_l.ravel())[1:]
        big = int(np.argmax(sizes)) + 1
        loose |= (lab_l > 0) & (lab_l != big)
    holes = ndi.binary_fill_holes(lam) & (~lam) & (pred != 3)
    susp = loose | holes | (ent >= float(np.percentile(ent, 95)))
    susp = ndi.binary_dilation(susp, iterations=2)
    cc, n_cc = ndi.label(susp)
    if n_cc == 0:
        return corrected
    # Rank proposed blobs strictly label-free by (physical_violation, area * mean_entropy)
    blobs = []
    for cid in range(1, n_cc + 1):
        m = cc == cid
        area = int(m.sum())
        if area < min_px:
            continue
        has_phys = int((loose[m] | holes[m]).any())
        blobs.append((has_phys, float(area * ent[m].mean()), cid))
    blobs.sort(reverse=True)
    for _, _, cid in blobs[:top_k]:
        m = cc == cid
        # Expert inspects the proposed region and applies the true class there
        corrected[m] = gt[m]
    return corrected


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--smoke", action="store_true", help="Fast local CPU sanity check (1 fold, 1 seed, 20 steps)")
    args = ap.parse_args()

    cfg = copy.deepcopy(LOCKED_CONFIG)
    if args.smoke:
        cfg.update(dict(base_steps=6, ft_steps=4, batch_size=2, folds=[0], seeds=[0], budgets=[3], random_draws=1, base_channels=8, init_seqs=2, smoke=True))
    else:
        cfg["smoke"] = False

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"[closed_loop_lamella] device={device} smoke={cfg['smoke']} config={cfg}", flush=True)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    seq_map = guards.lamella_seq_map()
    fold_map = guards.lamella_fold_map()
    data = load_dev_lamella(only_ids=sorted(fold_map.keys())[:24] if args.smoke else None)
    if args.smoke:
        fold_map = {k: v for k, v in fold_map.items() if k in data}

    records_path = OUT_DIR / ("rows_smoke.jsonl" if args.smoke else "rows.jsonl")
    done_keys = set()
    rows = []
    if records_path.exists():
        for line in open(records_path, encoding="utf-8"):
            if line.strip():
                r = json.loads(line)
                rows.append(r)
                done_keys.add((r["fold"], r["seed"], r["budget"], r["strategy"], r["draw"]))

    t0 = time.time()
    sanity_log = {"holdout_checked": True, "seq_leak_checked": True, "healthy_bases": 0, "total_bases": 0}

    for f in cfg["folds"]:
        tr_all = sorted([i for i, fl in fold_map.items() if fl != f])
        va_ids = sorted([i for i, fl in fold_map.items() if fl == f])
        guards.assert_no_seq_leak(tr_all, va_ids, f"fold_{f}")

        tr_seqs = sorted({seq_map[i] for i in tr_all})

        for seed in cfg["seeds"]:
            # Deterministic split of training sequences into Initial Lab Seed Set vs Unlabeled Stream
            s_rng = np.random.default_rng(1000 * seed + f)
            perm_seqs = list(s_rng.permutation(tr_seqs))
            init_seqs = set(perm_seqs[: cfg["init_seqs"]])
            init_ids = sorted([i for i in tr_all if seq_map[i] in init_seqs])
            stream_ids = sorted([i for i in tr_all if seq_map[i] not in init_seqs])

            # Skip fold/seed entirely if all strategies/budgets already cached
            needed = []
            for k in cfg["budgets"]:
                for strat in ("base", "arrival", "mc_worst_1m", "mc_diverse_1m", "mc_diverse_patch", "oracle"):
                    if (f, seed, k, strat, 0) not in done_keys:
                        needed.append((k, strat, 0))
                for dr in range(cfg["random_draws"]):
                    if (f, seed, k, "random", dr) not in done_keys:
                        needed.append((k, "random", dr))
            if not needed:
                print(f"  [skip cached] fold={f} seed={seed}", flush=True)
                continue

            # 1. Train ONE shared base model M0 for this (fold, seed)
            base_net = make_net(cfg["base_channels"], cfg["pools"], device)
            init_items = [(data[i][0], data[i][1]) for i in init_ids]
            l0, l1, gn = train_model(
                base_net, init_items, None, cfg["base_steps"], cfg["base_lr"],
                cfg["batch_size"], cfg["crop"], seed=100 * seed + f, device=device
            )
            va_preds0, _ = predict_all(base_net, data, va_ids, device)
            base_eval = eval_predictions(va_preds0, data, va_ids, seq_map)
            if not args.smoke:
                guards.assert_training_healthy(l0, l1, gn, np.concatenate([p.ravel() for p in va_preds0.values()]), context=f"base_f{f}_s{seed}")
            sanity_log["total_bases"] += 1
            sanity_log["healthy_bases"] += 1
            base_state = copy.deepcopy({k: v.cpu() for k, v in base_net.state_dict().items()})

            # 2. Run M0 on Unlabeled Stream and score 100% label-free with MaskCheck
            if args.smoke:
                stream_ids = stream_ids[:8]
                va_ids = va_ids[:6]
            st_preds, st_ents = predict_all(base_net, data, stream_ids, device)
            mc_scores = score_stream_maskcheck_1m(data, st_preds, stream_ids)
            scenes = cluster_scenes_unsupervised(data, stream_ids, cfg["scene_alike_r"])
            true_errs = {i: float((st_preds[i] != data[i][1]).mean()) for i in stream_ids}

            # Chronological arrival order: sequences in perm_seqs order after init_seqs
            arrival_order = [i for sc in perm_seqs[cfg["init_seqs"] :] for i in stream_ids if seq_map[i] == sc]
            worst_order = sorted(stream_ids, key=lambda i: (mc_scores[i], i))
            oracle_order = sorted(stream_ids, key=lambda i: (-true_errs[i], i))

            print(
                f"fold={f} seed={seed} M0: loss {l0:.3f}->{l1:.3f} val_seq_err={100*base_eval['seq_err']:.2f}% "
                f"(stream={len(stream_ids)} imgs, {len(set(scenes.values()))} scenes) [{time.time()-t0:.0f}s]",
                flush=True,
            )

            def run_ft(k: int, strat: str, dr: int, chosen_ids: list[str], patch_only: bool = False):
                if (f, seed, k, strat, dr) in done_keys:
                    return
                if strat == "base":
                    ev = base_eval
                    mean_picked_err = 0.0
                else:
                    ft_net = make_net(cfg["base_channels"], cfg["pools"], device)
                    ft_net.load_state_dict({kk: vv.to(device) for kk, vv in base_state.items()})
                    if patch_only:
                        new_items = [
                            (data[i][0], make_patch_corrected_mask(st_preds[i], data[i][1], st_ents[i], cfg["patch_top_k"], cfg["patch_min_px"]))
                            for i in chosen_ids
                        ]
                    else:
                        new_items = [(data[i][0], data[i][1]) for i in chosen_ids]
                    train_model(
                        ft_net, init_items, new_items, cfg["ft_steps"], cfg["ft_lr"],
                        cfg["batch_size"], cfg["crop"], seed=5000 + 100 * seed + 10 * f + k + dr, device=device
                    )
                    vp, _ = predict_all(ft_net, data, va_ids, device)
                    ev = eval_predictions(vp, data, va_ids, seq_map)
                    mean_picked_err = float(np.mean([true_errs[i] for i in chosen_ids]))
                    del ft_net
                    if device.type == "cuda":
                        torch.cuda.empty_cache()

                row = {
                    "fold": f, "seed": seed, "budget": k, "strategy": strat, "draw": dr,
                    "base_seq_err": base_eval["seq_err"],
                    "val_img_err": ev["img_err"],
                    "val_seq_err": ev["seq_err"],
                    "worst_decile_seq_err": ev["worst_decile_seq_err"],
                    "fg_miou": ev["fg_miou"],
                    "err_drop": base_eval["seq_err"] - ev["seq_err"],
                    "picked_stream_err": mean_picked_err,
                    "per_seq_err": ev["per_seq_err"],
                }
                with open(records_path, "a", encoding="utf-8") as fh:
                    fh.write(json.dumps(row) + "\n")
                rows.append(row)
                done_keys.add((f, seed, k, strat, dr))

            for k in cfg["budgets"]:
                run_ft(k, "base", 0, [])
                run_ft(k, "arrival", 0, arrival_order[:k])
                run_ft(k, "mc_worst_1m", 0, worst_order[:k])
                div_ids = select_diverse_worst(stream_ids, mc_scores, scenes, k)
                run_ft(k, "mc_diverse_1m", 0, div_ids)
                run_ft(k, "mc_diverse_patch", 0, div_ids, patch_only=True)
                run_ft(k, "oracle", 0, oracle_order[:k])
                for dr in range(cfg["random_draws"]):
                    r_rng = np.random.default_rng(9000 + 100 * seed + 10 * f + k * 7 + dr)
                    rand_ids = list(r_rng.choice(stream_ids, size=min(k, len(stream_ids)), replace=False))
                    run_ft(k, "random", dr, rand_ids)

            del base_net
            if device.type == "cuda":
                torch.cuda.empty_cache()

    # Aggregate paired per-sequence metrics & bootstrap CIs
    summary = {}
    md_lines = [
        "# Objective 4A: Closed-Loop Active Retraining on Lamella (5-Fold CV × 3 Seeds)",
        "",
        f"Runtime: `{time.time() - t0:.0f}s` | Device: `{device}` | Smoke: `{cfg['smoke']}`",
        "",
        "| Budget K | Strategy | Val Seq Error (%) | Error Drop vs M0 (pp) | Δ vs Random (pp, 95% seq CI) | Worst-Decile Seq Err (%) | FG Macro-IoU | Picked Stream Err (%) |",
        "|---:|---|---:|---:|---|---:|---:|---:|",
    ]
    oracle_sanity_ok = True
    for k in cfg["budgets"]:
        summary[str(k)] = {}
        # Build per-sequence average error across seeds & draws for each strategy
        seq_err_by_strat = {}
        for strat in ("base", "random", "arrival", "mc_worst_1m", "mc_diverse_1m", "mc_diverse_patch", "oracle"):
            sub = [r for r in rows if r["budget"] == k and r["strategy"] == strat]
            if not sub:
                continue
            acc = defaultdict(list)
            for r in sub:
                for sc, v in r["per_seq_err"].items():
                    acc[sc].append(v)
            seq_err_by_strat[strat] = {sc: float(np.mean(vs)) for sc, vs in acc.items()}

        rand_seq = seq_err_by_strat.get("random", {})
        base_seq = seq_err_by_strat.get("base", {})
        for strat in ("base", "random", "arrival", "mc_worst_1m", "mc_diverse_1m", "mc_diverse_patch", "oracle"):
            if strat not in seq_err_by_strat:
                continue
            sub = [r for r in rows if r["budget"] == k and r["strategy"] == strat]
            smap = seq_err_by_strat[strat]
            diff_vs_rand = {sc: 100.0 * (rand_seq[sc] - smap[sc]) for sc in smap if sc in rand_seq}
            ci_r = guards.cluster_bootstrap_ci(diff_vs_rand)
            err_pct = 100.0 * float(np.mean(list(smap.values())))
            drop_pp = 100.0 * float(np.mean([base_seq[sc] - smap[sc] for sc in smap if sc in base_seq]))
            wd_pct = 100.0 * float(np.mean([r["worst_decile_seq_err"] for r in sub]))
            miou = float(np.mean([r["fg_miou"] for r in sub]))
            pk_err = 100.0 * float(np.mean([r["picked_stream_err"] for r in sub]))
            summary[str(k)][strat] = {
                "seq_err_pct": err_pct,
                "drop_vs_base_pp": drop_pp,
                "gain_vs_random_pp": ci_r,
                "worst_decile_pct": wd_pct,
                "fg_miou": miou,
                "picked_stream_err_pct": pk_err,
            }
            ci_str = "—" if strat in ("base", "random") else f"{ci_r['mean']:+.3f} ({ci_r['ci_lo']:+.3f} to {ci_r['ci_hi']:+.3f})"
            md_lines.append(
                f"| {k} | `{strat}` | {err_pct:.2f}% | {drop_pp:+.2f} | {ci_str} | {wd_pct:.2f}% | {miou:.4f} | {pk_err:.2f}% |"
            )
        if "oracle" in summary[str(k)] and "random" in summary[str(k)]:
            if summary[str(k)]["oracle"]["gain_vs_random_pp"]["mean"] < -0.05:
                oracle_sanity_ok = False

    sanity_log["oracle_beats_or_matches_random"] = oracle_sanity_ok
    sanity_log["all_passed"] = bool(oracle_sanity_ok and sanity_log["healthy_bases"] == sanity_log["total_bases"])
    md_lines.append("")
    md_lines.append(f"Sanity audit: `all_passed={sanity_log['all_passed']}` (`oracle_beats_or_matches_random={oracle_sanity_ok}`).")

    report_target = (OUT_DIR / "report_smoke.md") if args.smoke else REPORT_MD
    receipt_target = (OUT_DIR / "receipt_smoke.json") if args.smoke else RECEIPT_JSON
    report_target.write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    guards.stamp_result(receipt_target, __file__, "night2_closed_loop_lamella", cfg, summary, sanity_log)
    print("\n".join(md_lines), flush=True)


if __name__ == "__main__":
    main()
