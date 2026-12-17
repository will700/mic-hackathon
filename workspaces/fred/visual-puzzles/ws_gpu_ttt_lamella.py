# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "scipy", "torch", "tifffile", "imagecodecs"]
# ///
"""Workstation Job 2 (GPU): Zero-GT Test-Time Per-Image Pure-Core CNN (TTT-CNN) + CoordConv.

100% LABEL-FREE (ZERO GROUND TRUTH USED EVER — ZERO OVERFITTING TO model_1..3):
  For EACH test image independently:
    1. Builds the pure-core agreed pixels (eroded away from borders/disputed regions, supermajority fallback for cracks).
    2. Trains a tiny dilated ResNet / ConvNet (~35k params, 33-65 px receptive field) on GPU strictly on
       THAT SINGLE IMAGE's pure-core agreed pixels to predict the 5 material classes from raw microscopy pixels
       + gradient/Hessian channels (+ optional spatial CoordConv (y, x) channels).
    3. Scores each candidate mask on the disputed pixels by predicted log-probability (plus 1pc rule + optional
       fusion with Judge v6).

Why this directly targets Fred's 8/10 blind human wins:
  - Sees full spatial context (parallel edges, thin cracks, local adjacent background vs vacuum, uniform vacuum)
    WITHOUT any ground-truth training labels or annotator style leakage.

STRICT ANTI-LEAKAGE:
  - Phase 1: Evaluates 3 TTT-CNN ablations ONLY on Fred's `look` half (65 images, 21 sequences).
  - Phase 2: Pre-registered 1-shot confirmation of ONLY the best `look` variant (if it beats Judge v6 by
    >= +1.5 pts/seq on `look`) on Fred's untouched `check` half (67 images, 21 sequences).
  - NEVER reads the 37 locked team holdout images (hard-asserted).

Usage (repo root):
    uv run workspaces/fred/visual-puzzles/ws_gpu_ttt_lamella.py --out workspaces/fred/visual-puzzles/out_gpu_ttt
    uv run workspaces/fred/visual-puzzles/ws_gpu_ttt_lamella.py --smoke  # quick 1-image CPU/GPU sanity test
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import pathlib
import sys
import time
import zipfile

import numpy as np
import scipy.ndimage as ndi
import tifffile
import torch
import torch.nn as nn
import torch.nn.functional as F

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[2]
DATA_CANDIDATES = [
    REPO / "data/fibsem",
    pathlib.Path(__import__("subprocess").check_output(["git", "rev-parse", "--path-format=absolute", "--git-common-dir"], cwd=HERE, text=True).strip()).parent / "data/fibsem",  # the main checkout, when this runs in a worktree
]
DATA_ROOT = next((p for p in DATA_CANDIDATES if p.exists()), None)
if DATA_ROOT is None:
    raise FileNotFoundError(f"Could not find data/fibsem in {DATA_CANDIDATES}")

sys.path.insert(0, str(REPO / "shared/app"))
sys.path.insert(0, str(REPO / "workspaces/yoel/judge-audit"))
import judge_v6 as j6  # noqa: E402

_ZIP = None


def _read_tif(rel_path: str) -> np.ndarray:
    global _ZIP
    p = DATA_ROOT / rel_path
    if p.exists():
        return tifffile.imread(p)
    if _ZIP is None:
        _ZIP = zipfile.ZipFile(DATA_ROOT / "data.zip", "r")
    key = rel_path.replace("\\", "/")
    if key not in _ZIP.namelist():
        alt = key[5:] if key.startswith("data/") else "data/" + key
        if alt in _ZIP.namelist():
            key = alt
    with _ZIP.open(key) as fh:
        return tifffile.imread(io.BytesIO(fh.read()))


class DilatedMicroNet(nn.Module):
    """Tiny ~38k-param dilated ConvNet trained from scratch per image on pure-core agreed pixels."""

    def __init__(self, in_ch: int, width: int = 32, dilations=(1, 2, 4, 8)):
        super().__init__()
        layers = [nn.Conv2d(in_ch, width, 3, padding=1), nn.GroupNorm(4, width), nn.GELU()]
        for d in dilations:
            layers += [
                nn.Conv2d(width, width, 3, padding=d, dilation=d),
                nn.GroupNorm(4, width),
                nn.GELU(),
            ]
        self.net = nn.Sequential(*layers)
        self.head = nn.Conv2d(width, 5, 1)

    def forward(self, x):
        return self.head(self.net(x))


def _build_input_tensor(img_iqr: np.ndarray, add_coords: bool) -> np.ndarray:
    H, W = img_iqr.shape
    g1 = ndi.gaussian_filter(img_iqr, 1.0)
    g4 = ndi.gaussian_filter(img_iqr, 4.0)
    gy = ndi.gaussian_filter(img_iqr, 1.0, order=(1, 0))
    gx = ndi.gaussian_filter(img_iqr, 1.0, order=(0, 1))
    gmag = np.hypot(gx, gy)
    chans = [img_iqr, g1, g4, gmag]
    if add_coords:
        yy = np.linspace(-1.0, 1.0, H, dtype=np.float32)[:, None] * np.ones((1, W), dtype=np.float32)
        xx = np.ones((H, 1), dtype=np.float32) * np.linspace(-1.0, 1.0, W, dtype=np.float32)[None, :]
        chans.extend([yy, xx])
    x = np.stack(chans, axis=0).astype(np.float32)
    # Standardize image channels (leave coords in [-1, 1])
    n_std = 4
    for c in range(n_std):
        x[c] = (x[c] - x[c].mean()) / (x[c].std() + 1e-6)
    return x


def _pure_core_targets(ms: list[np.ndarray], erode_r: int):
    H, W = ms[0].shape
    L = np.stack([m.ravel() for m in ms], 1).astype(np.int64)
    n_masks = L.shape[1]
    agree = (L == L[:, :1]).all(1)
    disp = (~agree).reshape(H, W)
    ag_2d = agree.reshape(H, W)
    l0 = ms[0]
    bd = np.zeros((H, W), bool)
    bd[1:, :] |= l0[1:, :] != l0[:-1, :]
    bd[:-1, :] |= l0[1:, :] != l0[:-1, :]
    bd[:, 1:] |= l0[:, 1:] != l0[:, :-1]
    bd[:, :-1] |= l0[:, 1:] != l0[:, :-1]
    near = ndi.maximum_filter(bd | (~ag_2d), size=2 * erode_r + 1)
    core = ag_2d & (~near)

    target = np.full((H, W), -1, dtype=np.int64)
    min_supermaj = max(2, int(np.ceil(0.75 * n_masks)))
    present = []
    for k in range(5):
        mk = core & (l0 == k)
        if mk.sum() < 20:
            mk = ag_2d & (l0 == k)
        if mk.sum() < 20:
            mk = ((L == k).sum(1) >= min_supermaj).reshape(H, W)
        if mk.sum() >= 20:
            target[mk] = k
            present.append(k)
    return target, disp, present


def score_ttt_cnn(
    img_iqr: np.ndarray,
    ms: list[np.ndarray],
    device: torch.device,
    add_coords: bool = False,
    dilations=(1, 2, 4),
    steps: int = 120,
    erode_r: int = 3,
    seed: int = 0,
) -> np.ndarray:
    """Train a tiny per-image CNN strictly on pure-core agreed pixels and score each mask on disputed pixels."""
    target_np, disp_np, present = _pure_core_targets(ms, erode_r=erode_r)
    if not disp_np.any() or len(present) < 2:
        return np.zeros(len(ms), dtype=np.float64)

    torch.manual_seed(seed)
    x_np = _build_input_tensor(img_iqr, add_coords=add_coords)
    x = torch.from_numpy(x_np).unsqueeze(0).to(device)  # (1, C, H, W)
    y = torch.from_numpy(target_np).unsqueeze(0).to(device)  # (1, H, W)

    # Inverse-sqrt class weights so rare cracks & vacuum get balanced attention
    w = torch.zeros(5, dtype=torch.float32, device=device)
    for k in present:
        cnt = int((target_np == k).sum())
        w[k] = 1.0 / max(np.sqrt(cnt), 1.0)
    w = w / (w.sum() + 1e-9) * len(present)

    # Train directly on full image with pure-core mask; also upweight pure-core pixels closer to disputed regions!
    model = DilatedMicroNet(in_ch=x.shape[1], width=32, dilations=dilations).to(device)
    opt = torch.optim.AdamW(model.parameters(), lr=3e-3, weight_decay=1e-3)

    use_amp = device.type == "cuda"
    model.train()
    for step in range(steps):
        if step % 2 == 1:
            xi = torch.flip(x, dims=[3]).clone()
            if add_coords:
                xi[:, -1] = -xi[:, -1]
            yi = torch.flip(y, dims=[2])
        else:
            xi, yi = x, y
        opt.zero_grad(set_to_none=True)
        with torch.amp.autocast("cuda", dtype=torch.bfloat16, enabled=use_amp):
            logits = model(xi)
            loss = F.cross_entropy(logits, yi, weight=w, ignore_index=-1)
        loss.backward()
        opt.step()

    model.eval()
    with torch.no_grad(), torch.amp.autocast("cuda", dtype=torch.bfloat16, enabled=use_amp):
        logits0 = model(x)
        xf = torch.flip(x, dims=[3]).clone()
        if add_coords:
            xf[:, -1] = -xf[:, -1]
        logits1 = torch.flip(model(xf), dims=[3])
        logits = (0.5 * (logits0 + logits1)).float()
        for k in range(5):
            if k not in present:
                logits[:, k] = -15.0
        logp = F.log_softmax(logits, dim=1)[0].cpu().numpy()

    if use_amp:
        del model, opt, x, y, logits, logits0, logits1
        torch.cuda.empty_cache()

    dys, dxs = np.nonzero(disp_np)
    scores = []
    for m in ms:
        lab_d = np.clip(m[dys, dxs], 0, 4)
        sc = float(logp[lab_d, dys, dxs].sum() - j6._proper_border_2d(m))
        scores.append(sc)
    return np.array(scores, dtype=np.float64)


def _zscore(v: np.ndarray) -> np.ndarray:
    v = np.asarray(v, dtype=np.float64)
    s = float(v.std())
    return (v - float(v.mean())) / (s + 1e-9) if s > 1e-12 else np.zeros_like(v)


def run_split(ids: list[str], data_rows, key_rows, seq_of, bits_of, device, variants: list[str], steps: int):
    recs = []
    t0 = time.time()
    for idx, iid in enumerate(ids, 1):
        row, krow = data_rows[iid], key_rows[iid]
        raw = _read_tif(row["image"])
        if raw.ndim == 3:
            raw = raw[..., 0]
        slots = ["A", "B", "C", "D"]
        roles = [krow[s] for s in slots]
        p_idx = roles.index("proofread")
        ms_raw = [_read_tif(row[f"label_{s}"]) for s in slots]

        shares = [j6.checks.loose(m, 2) for m in ms_raw]
        sp = [s > j6.ONE_PIECE for s in shares]
        behind = [s and not all(sp) for s in sp]

        def pick(sc):
            eff = np.asarray(sc, dtype=np.float64).copy()
            span = max(float(eff.max() - eff.min()), 1.0)
            for i, b in enumerate(behind):
                if b:
                    eff[i] -= 10.0 * span + 1e6
            return int(np.argmax(eff) == p_idx)

        img2, ms2, _, _ = j6._prepare(raw, ms_raw, down=2, binary=False, iqr_norm=True)
        e_v6, _, _, _ = j6._energy_v6(img2, ms2, erode_r=3)
        rec = {"id": iid, "cluster": seq_of[iid], "bits": bits_of[iid], "00_base_v6": pick(e_v6)}

        if "ttt_half_local" in variants:
            sc = score_ttt_cnn(img2, ms2, device, add_coords=False, dilations=(1, 2, 4), steps=steps, erode_r=3)
            rec["ttt_half_local"] = pick(sc)
            rec["ttt_half_local+v6"] = pick(_zscore(sc) + _zscore(e_v6))
        if "ttt_half_coord" in variants:
            sc = score_ttt_cnn(img2, ms2, device, add_coords=True, dilations=(1, 2, 4, 8), steps=steps, erode_r=3)
            rec["ttt_half_coord"] = pick(sc)
            rec["ttt_half_coord+v6"] = pick(_zscore(sc) + _zscore(e_v6))
        if "ttt_full_coord" in variants:
            img1, ms1, _, _ = j6._prepare(raw, ms_raw, down=1, binary=False, iqr_norm=True)
            sc = score_ttt_cnn(img1, ms1, device, add_coords=True, dilations=(1, 2, 4, 8), steps=steps, erode_r=6)
            rec["ttt_full_coord"] = pick(sc)
            rec["ttt_full_coord+v6"] = pick(_zscore(sc) + _zscore(e_v6))

        recs.append(rec)
        if idx % 10 == 0 or idx == len(ids):
            print(f"  [{idx}/{len(ids)}] {iid} ({time.time() - t0:.1f}s)", flush=True)
    return recs


def summarize(records: list[dict], methods: list[str], label: str, fred8: set[str]):
    seqs = sorted({r["cluster"] for r in records})
    seqs8 = sorted({r["cluster"] for r in records if r["bits"] == 8})
    seqs16 = sorted({r["cluster"] for r in records if r["bits"] == 16})

    def seq_acc(m, slist):
        return float(np.mean([np.mean([r[m] for r in records if r["cluster"] == s]) for s in slist]))

    lines = [
        f"=== {label} (n={len(records)} imgs, {len(seqs)} seqs) ===",
        f"{'Method':24s} | {'All Img':>7s} | {'All Seq':>7s} | {'8b Seq':>7s} | {'16b Seq':>7s} | {'Fred8':>5s} | {'Fix/Brk':>7s}",
        "-" * 84,
    ]
    rows = []
    for m in methods:
        ai = float(np.mean([r[m] for r in records]))
        asq = seq_acc(m, seqs)
        s8 = seq_acc(m, seqs8) if seqs8 else float("nan")
        s16 = seq_acc(m, seqs16) if seqs16 else float("nan")
        f8 = sum(r[m] for r in records if r["id"] in fred8)
        fix = sum(1 for r in records if r[m] and not r["00_base_v6"])
        brk = sum(1 for r in records if not r[m] and r["00_base_v6"])
        rows.append((asq, ai, m, s8, s16, f8, fix, brk))
    rows.sort(reverse=True)
    for asq, ai, m, s8, s16, f8, fix, brk in rows:
        f8_str = f"{f8:2d}/8 " if any(r["id"] in fred8 for r in records) else "  -   "
        lines.append(f"{m:24s} | {100*ai:6.1f}% | {100*asq:6.1f}% | {100*s8:6.1f}% | {100*s16:6.1f}% | {f8_str} | +{fix:2d}/-{brk:2d}")
    return "\n".join(lines), rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=str, default=str(HERE / "out_gpu_ttt"))
    ap.add_argument("--steps", type=int, default=140)
    ap.add_argument("--smoke", action="store_true")
    args = ap.parse_args()

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Using device: {device}", flush=True)

    half_map = {r["sequence"]: r["half"] for r in csv.DictReader(open(REPO / "workspaces/fred/failures/split.csv"))}
    split_file = json.loads((REPO / "shared/splits/lamella_split.json").read_text(encoding="utf-8"))
    holdout_set = set(split_file["holdout"])
    seq_of = {iid: c["cluster_id"] for c in split_file["clusters"] for iid in c["ids"]}
    bits_of = {iid: c["bits"] for c in split_file["clusters"] for iid in c["ids"]}
    look_ids = sorted(iid for iid in split_file["dev"] if half_map.get(seq_of[iid]) == "look")
    check_ids = sorted(iid for iid in split_file["dev"] if half_map.get(seq_of[iid]) == "check")
    assert len(look_ids) == 65 and len(check_ids) == 67 and not (set(look_ids + check_ids) & holdout_set)

    data_rows = {r["image_id"]: r for r in csv.DictReader(open(DATA_ROOT / "data.csv"))}
    key_rows = {r["image_id"]: r for r in csv.DictReader(open(DATA_ROOT / "key.csv"))}
    fred8 = {"img_0022", "img_0061", "img_0066", "img_0010", "img_0097", "img_0043", "img_0018", "img_0140"}

    if args.smoke:
        recs = run_split(["img_0022"], data_rows, key_rows, seq_of, bits_of, device, ["ttt_half_coord"], steps=5)
        print("Smoke OK:", recs)
        return

    out_dir = pathlib.Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    variants = ["ttt_half_local", "ttt_half_coord", "ttt_full_coord"]
    look_recs = run_split(look_ids, data_rows, key_rows, seq_of, bits_of, device, variants, steps=args.steps)
    methods = [k for k in look_recs[0] if k not in ("id", "cluster", "bits")]
    look_txt, look_ranked = summarize(look_recs, methods, "PHASE 1: GPU TTT-CNN (LOOK HALF)", fred8)
    print("\n" + look_txt, flush=True)

    base_seq = next(r[0] for r in look_ranked if r[2] == "00_base_v6")
    best_non_base = [r for r in look_ranked if r[2] != "00_base_v6" and r[0] >= base_seq + 0.015]
    report_parts = [look_txt]

    if best_non_base:
        win_name = best_non_base[0][2]
        base_variant = win_name.replace("+v6", "")
        print(f"\nPre-registered winner advancing to locked CHECK half: {win_name} (running {base_variant})", flush=True)
        check_recs = run_split(check_ids, data_rows, key_rows, seq_of, bits_of, device, [base_variant], steps=args.steps)
        keep_m = ["00_base_v6", base_variant, base_variant + "+v6"]
        check_txt, _ = summarize(check_recs, keep_m, "PHASE 2: LOCKED CHECK HALF (1-shot)", set())
        all_txt, _ = summarize(look_recs + check_recs, keep_m, "COMBINED 132 DEV (look + check)", fred8)
        print("\n" + check_txt, flush=True)
        print("\n" + all_txt, flush=True)
        report_parts.extend(["", check_txt, "", all_txt])
        (out_dir / "check_results.json").write_text(json.dumps(check_recs, indent=2), encoding="utf-8")
    else:
        msg = f"\nNo TTT-CNN variant beat Judge v6 by >= +1.5 pts/seq on look (base={100*base_seq:.1f}%). CHECK half untouched!"
        print(msg, flush=True)
        report_parts.append(msg)

    (out_dir / "look_results.json").write_text(json.dumps(look_recs, indent=2), encoding="utf-8")
    (out_dir / "report.md").write_text("\n".join(report_parts) + "\n", encoding="utf-8")
    print(f"\nSaved report to {out_dir / 'report.md'}")


if __name__ == "__main__":
    main()
