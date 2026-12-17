"""Build the zero-jargon "Human Eyes vs. AI" Lamella visual puzzle game.

Outputs TWO versions from one source of truth:
  1. shared/explorer/web/puzzles/index.html  (~25 KB live web page for the whole team at
     https://seg-explorer.vercel.app/puzzles/ — reads existing /data/fibsem/ images & masks,
     zero dataset files in git, zero data re-upload needed).
  2. workspaces/fred/visual-puzzles/site/index.html  (git-ignored offline self-contained version
     that Fred can double-click locally with no server).

Strictly uses ONLY the 65 images in Fred's `look` half (`workspaces/fred/failures/split.csv`).
Never touches the 67 `check` images or the 37 locked team `holdout` images (hard-asserted).

Run:
    python workspaces/fred/visual-puzzles/build_puzzles.py
"""
from __future__ import annotations

import base64
import csv
import io
import json
import pathlib
import re
import sys
import zipfile
from collections import defaultdict

import numpy as np
import scipy.ndimage as ndi
import tifffile
from PIL import Image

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

CLASS_NAMES = {
    0: "Background",
    1: "Platinum cap",
    2: "Lamella slab",
    3: "Crack",
    4: "Vacuum",
}

OFFLINE_W, OFFLINE_H = 1024, 682
LIVE_W, LIVE_H = 768, 512  # matches shared/explorer/prep/fibsem.py exactly

_ZIP_HANDLE = None


def _read_tif(rel_path: str) -> np.ndarray:
    global _ZIP_HANDLE
    p = DATA_ROOT / rel_path
    if p.exists():
        return tifffile.imread(p)
    zpath = DATA_ROOT / "data.zip"
    if _ZIP_HANDLE is None:
        _ZIP_HANDLE = zipfile.ZipFile(zpath, "r")
    key = rel_path.replace("\\", "/")
    if key not in _ZIP_HANDLE.namelist():
        alt = key[5:] if key.startswith("data/") else "data/" + key
        if alt in _ZIP_HANDLE.namelist():
            key = alt
    with _ZIP_HANDLE.open(key) as fh:
        return tifffile.imread(io.BytesIO(fh.read()))


def _to_data_uri_jpg(arr_u8: np.ndarray, quality: int = 84) -> str:
    buf = io.BytesIO()
    Image.fromarray(arr_u8).save(buf, format="JPEG", quality=quality, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def _to_data_uri_png(arr_u8: np.ndarray) -> str:
    buf = io.BytesIO()
    Image.fromarray(arr_u8).save(buf, format="PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def _stretch_normal(raw: np.ndarray) -> np.ndarray:
    a = raw.astype(np.float32)
    lo, hi = np.percentile(a, [1.0, 99.0])
    a = np.clip((a - lo) / (hi - lo + 1e-6), 0.0, 1.0)
    return (a * 255.0).round().astype(np.uint8)


def _stretch_boost(raw: np.ndarray) -> np.ndarray:
    a = raw.astype(np.float32)
    lo, hi = np.percentile(a, [0.5, 99.5])
    a = np.clip((a - lo) / (hi - lo + 1e-6), 0.0, 1.0)
    a = np.power(a, 0.55)
    local_mean = ndi.gaussian_filter(a, sigma=18.0)
    local_sd = np.sqrt(np.maximum(ndi.gaussian_filter(a * a, sigma=18.0) - local_mean * local_mean, 1e-5))
    loc = np.clip((a - local_mean) / (3.0 * local_sd + 0.08) * 0.5 + 0.5, 0.0, 1.0)
    out = np.clip(0.55 * a + 0.45 * loc, 0.0, 1.0)
    return (out * 255.0).round().astype(np.uint8)


def _v6_attribution(raw: np.ndarray, ms_raw: list[np.ndarray], p_idx: int):
    cfg = j6.CFG["lamella"]
    img_iqr, ms, ms_full, _ = j6._prepare(raw, ms_raw, cfg["down"], binary=False, iqr_norm=True)
    energies, _, disp_2d, _ = j6._energy_v6(img_iqr, ms, erode_r=3)
    shares = [j6.checks.loose(m, 2) for m in ms_full]
    split = [s > j6.ONE_PIECE for s in shares]
    behind = [s and not all(split) for s in split]

    eff = energies.copy()
    span = max(float(eff.max() - eff.min()), 1.0)
    for i, b in enumerate(behind):
        if b:
            eff[i] -= 10.0 * span + 1e6
    pick_idx = int(np.argmax(eff))

    H, W = img_iqr.shape
    m3 = ndi.gaussian_filter(img_iqr, 3.0)
    sd3 = np.sqrt(np.maximum(ndi.gaussian_filter(img_iqr * img_iqr, 3.0) - m3 * m3, 0.0))
    F = np.stack([m3, ndi.gaussian_filter(img_iqr, 8.0), np.log(sd3 + 1e-3)], -1).reshape(-1, 3).astype(np.float64)
    F = (F - F.mean(0)) / (F.std(0) + 1e-6)
    L = np.stack([m.ravel() for m in ms], 1).astype(int)
    n_masks = L.shape[1]
    agree = (L == L[:, :1]).all(1)
    disp = ~agree
    min_supermaj = max(2, int(np.ceil(0.75 * n_masks)))

    ag_2d = agree.reshape(H, W)
    l0 = ms[0]
    bd = np.zeros((H, W), bool)
    bd[1:, :] |= l0[1:, :] != l0[:-1, :]
    bd[:-1, :] |= l0[1:, :] != l0[:-1, :]
    bd[:, 1:] |= l0[:, 1:] != l0[:, :-1]
    bd[:, :-1] |= l0[:, 1:] != l0[:, :-1]
    near = ndi.binary_dilation(bd | (~ag_2d), iterations=3)
    core = (ag_2d & (~near)).ravel()

    F_disp = F[disp]
    L_disp = L[disp]
    ll = np.full((len(F_disp), 5), -1e9, dtype=np.float64)
    for k in range(5):
        p = np.flatnonzero(core & (L[:, 0] == k))
        if len(p) < 20:
            p = np.flatnonzero(agree & (L[:, 0] == k))
        if len(p) < 20:
            p = np.flatnonzero((L == k).sum(1) >= min_supermaj)
        if len(p) < 20:
            continue
        Z = F[p]
        mu = Z.mean(0)
        C = np.atleast_2d(np.cov(Z.T)) + 1e-3 * np.eye(3)
        Ci = np.linalg.inv(C)
        dd = F_disp - mu
        ll[:, k] = -0.5 * (np.einsum("ij,jk,ik->i", dd, Ci, dd) + np.linalg.slogdet(C)[1])

    lp = ll - np.logaddexp.reduce(ll, axis=1, keepdims=True)
    idx = np.arange(len(L_disp))
    adv_disp = lp[idx, L_disp[:, pick_idx]] - lp[idx, L_disp[:, p_idx]]
    adv_map = np.zeros((H, W), dtype=np.float64)
    adv_map[disp_2d] = adv_disp

    adv_full = np.repeat(np.repeat(adv_map, 2, axis=0), 2, axis=1)
    adv_full = adv_full[: ms_raw[0].shape[0], : ms_raw[0].shape[1]]
    return pick_idx, float(eff[pick_idx] - eff[p_idx]), adv_full


def _find_top_spots(truth: np.ndarray, pick: np.ndarray, adv_full: np.ndarray, disp_w: int, disp_h: int):
    H, W = truth.shape
    sx, sy = disp_w / W, disp_h / H
    diff = truth != pick
    clustered = ndi.binary_dilation(diff, iterations=6)
    lbl, n_cc = ndi.label(clustered)

    spots = []
    for cid in range(1, n_cc + 1):
        reg = (lbl == cid) & diff
        px = int(reg.sum())
        if px < 25:
            continue
        ys, xs = np.nonzero(reg)
        adv_pos = float(np.maximum(adv_full[reg], 0.0).sum())
        pairs = defaultdict(int)
        for a, b in zip(truth[reg], pick[reg]):
            pairs[(int(a), int(b))] += 1
        (ca, cb), _ = max(pairs.items(), key=lambda kv: kv[1])

        x0, x1 = int(xs.min()), int(xs.max())
        y0, y1 = int(ys.min()), int(ys.max())
        bw, bh = max(x1 - x0, 120), max(y1 - y0, 100)
        pad_x, pad_y = max(int(bw * 0.65), 85), max(int(bh * 0.65), 75)
        cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
        half_w = min(max(bw * 0.5 + pad_x, 140), W * 0.48)
        half_h = min(max(bh * 0.5 + pad_y, 100), H * 0.48)
        target_ar = 1.5
        if half_w / max(half_h, 1) < target_ar:
            half_w = min(half_h * target_ar, W * 0.48)
        else:
            half_h = min(half_w / target_ar, H * 0.48)
        bx0 = int(max(0, min(W - 2 * half_w, cx - half_w)))
        by0 = int(max(0, min(H - 2 * half_h, cy - half_h)))
        bx1 = int(min(W, bx0 + 2 * half_w))
        by1 = int(min(H, by0 + 2 * half_h))

        score = adv_pos * 2.0 + px * 0.4
        spots.append(
            dict(
                score=score,
                px=px,
                truth_cls=CLASS_NAMES[ca],
                pick_cls=CLASS_NAMES[cb],
                box=[round(bx0 * sx), round(by0 * sy), round(bx1 * sx), round(by1 * sy)],
                label=f"{CLASS_NAMES[ca]} vs {CLASS_NAMES[cb]} ({px:,} px)",
            )
        )

    spots.sort(key=lambda s: -s["score"])
    top = spots[:3]
    for idx, s in enumerate(top, 1):
        s["title"] = f"Spot {idx}"
        del s["score"]
    return top


def _plain_english_why(truth: np.ndarray, pick: np.ndarray, bits: int, broke_v5: bool) -> str:
    diff = truth != pick
    total_px = int(diff.sum())
    pct = 100.0 * total_px / truth.size
    pairs = defaultdict(int)
    for a in range(5):
        for b in range(5):
            if a == b:
                continue
            cnt = int(((truth == a) & (pick == b)).sum())
            if cnt > 0:
                pairs[(a, b)] = cnt

    if not pairs:
        return "The two masks were almost identical."
    (a1, b1), cnt1 = max(pairs.items(), key=lambda kv: kv[1])
    share1 = 100.0 * cnt1 / max(total_px, 1)

    extra = ""
    if broke_v5:
        extra = " (Extra note: our older AI actually got this one right, and the new version slipped on it!)"
    elif bits == 16:
        extra = " (This is a dark 16-bit image — try the 'Boost darks' switch!)"
    elif a1 == 3 or b1 == 3:
        extra = " (Involves a crack — tiny cracks often confuse automatic brightness checks.)"

    return (
        f"The two outlines disagree on {pct:.2f}% of the image ({total_px:,} pixels). "
        f"Mostly ({share1:.0f}% of the difference), the wrong outline labelled {CLASS_NAMES[a1]} as {CLASS_NAMES[b1]}."
        + extra
    )


def select_puzzle_images(look_ids: list[str], v6_rows: dict, v5_rows: dict, diff_counts: dict[str, int]):
    by_seq = defaultdict(list)
    for iid in look_ids:
        if not v6_rows[iid]["p_first"]:
            r = v6_rows[iid]
            broke_v5 = bool(v5_rows[iid]["p_first"])
            by_seq[(r["cluster"], r["bit_depth"])].append((iid, broke_v5, diff_counts.get(iid, 0)))

    selected = []
    for (seq, bits), items in sorted(by_seq.items()):
        if seq == "c02":
            both = [x for x in items if not x[1]]
            broke = [x for x in items if x[1]]
            if both:
                both.sort(key=lambda x: -x[2])
                selected.append((both[0][0], seq, bits, False))
            if broke:
                broke.sort(key=lambda x: -x[2])
                selected.append((broke[0][0], seq, bits, True))
        elif seq == "c20":
            items.sort(key=lambda x: -x[2])
            selected.append((items[0][0], seq, bits, items[0][1]))
            if len(items) >= 3:
                selected.append((items[len(items) // 2][0], seq, bits, items[len(items) // 2][1]))
        else:
            items.sort(key=lambda x: -x[2])
            selected.append((items[0][0], seq, bits, items[0][1]))

    selected.sort(key=lambda t: (t[2] == 16, -diff_counts.get(t[0], 0)))
    return selected


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Human Eyes vs. AI — Lamella Visual Mysteries</title>
<style>
  :root {
    --bg: #0f141b;
    --panel: #18202b;
    --panel2: #202a38;
    --border: #2c394b;
    --text: #eef3f9;
    --muted: #98a8bc;
    --accent: #38bdf8;
    --green: #22c55e;
    --amber: #f59e0b;
    --red: #ef4444;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    background: var(--bg); color: var(--text); line-height: 1.45;
  }
  header {
    display: flex; align-items: center; justify-content: space-between; gap: 12px;
    padding: 12px 18px; background: var(--panel); border-bottom: 1px solid var(--border);
    flex-wrap: wrap;
  }
  header h1 { margin: 0; font-size: 18px; font-weight: 700; letter-spacing: -0.01em; }
  header .sub { color: var(--muted); font-size: 13px; }
  .progress-wrap { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
  .dots { display: flex; gap: 5px; flex-wrap: wrap; }
  .dot {
    width: 24px; height: 24px; border-radius: 6px; border: 1px solid var(--border);
    background: var(--panel2); color: var(--muted); font-size: 12px; font-weight: 600;
    display: flex; align-items: center; justify-content: center; cursor: pointer;
    transition: all 0.15s;
  }
  .dot:hover { border-color: var(--accent); color: var(--text); }
  .dot.active { border-color: var(--accent); background: rgba(56,189,248,0.18); color: #fff; }
  .dot.win { background: rgba(34,197,94,0.22); border-color: var(--green); color: #86efac; }
  .dot.same { background: rgba(245,158,11,0.22); border-color: var(--amber); color: #fde68a; }
  .dot.unsure { background: rgba(148,163,184,0.2); border-color: #64748b; color: #cbd5e1; }

  .btn {
    background: var(--panel2); color: var(--text); border: 1px solid var(--border);
    padding: 8px 13px; border-radius: 8px; font-size: 13px; font-weight: 600;
    cursor: pointer; transition: all 0.15s;
  }
  .btn:hover { border-color: var(--accent); background: #263344; }
  .btn.primary { background: var(--accent); color: #08121c; border-color: var(--accent); }
  .btn.primary:hover { background: #7dd3fc; }
  .btn.active { background: rgba(56,189,248,0.22); border-color: var(--accent); color: #7dd3fc; }
  .btn.sm { padding: 5px 10px; font-size: 12px; }

  .legend {
    display: flex; align-items: center; gap: 14px; flex-wrap: wrap;
    padding: 8px 18px; background: #131922; border-bottom: 1px solid var(--border);
    font-size: 12px; color: var(--muted);
  }
  .swatch { display: inline-flex; align-items: center; gap: 6px; }
  .swatch i { display: inline-block; width: 12px; height: 12px; border-radius: 3px; border: 1px solid rgba(255,255,255,0.25); }

  main {
    display: grid; grid-template-columns: minmax(0, 1fr) 390px; gap: 16px;
    padding: 16px 18px; max-width: 1600px; margin: 0 auto;
  }
  @media (max-width: 1050px) { main { grid-template-columns: 1fr; } }

  .viewer-card, .side-card {
    background: var(--panel); border: 1px solid var(--border); border-radius: 12px;
    padding: 14px;
  }
  .toolbar {
    display: flex; align-items: center; justify-content: space-between; gap: 8px;
    flex-wrap: wrap; margin-bottom: 10px;
  }
  .seg { display: flex; gap: 6px; flex-wrap: wrap; align-items: center; }

  .stage-wrap {
    position: relative; background: #070a0e; border-radius: 10px; overflow: hidden;
    border: 1px solid var(--border); aspect-ratio: 3 / 2; user-select: none; touch-action: none;
  }
  canvas#stage { width: 100%; height: 100%; display: block; cursor: grab; }
  canvas#stage:active { cursor: grabbing; }

  .badge-float {
    position: absolute; top: 10px; left: 10px; background: rgba(10,15,22,0.88);
    border: 1px solid rgba(255,255,255,0.16); padding: 5px 10px; border-radius: 8px;
    font-size: 13px; font-weight: 700; pointer-events: none;
  }
  .hover-tip {
    position: absolute; bottom: 10px; left: 10px; background: rgba(10,15,22,0.9);
    border: 1px solid rgba(255,255,255,0.16); padding: 6px 10px; border-radius: 8px;
    font-size: 12px; color: #e2e8f0; pointer-events: none; max-width: calc(100% - 190px);
  }
  .mini-wrap {
    position: absolute; bottom: 10px; right: 10px; width: 150px; height: 100px;
    border: 1px solid rgba(255,255,255,0.3); border-radius: 6px; overflow: hidden;
    background: #000; box-shadow: 0 4px 16px rgba(0,0,0,0.6); cursor: pointer;
  }
  @media (max-width: 600px) { .mini-wrap { width: 105px; height: 70px; } .hover-tip { max-width: calc(100% - 130px); font-size: 11px; } }
  canvas#mini { width: 100%; height: 100%; display: block; }

  .spots-bar {
    display: flex; align-items: center; gap: 6px; flex-wrap: wrap; margin-top: 10px;
  }
  .spots-bar span.lbl { font-size: 12px; color: var(--muted); }

  .side-card h2 { margin: 0 0 6px; font-size: 16px; }
  .meta-line { font-size: 12px; color: var(--muted); margin-bottom: 12px; }
  .box {
    background: var(--panel2); border: 1px solid var(--border); border-radius: 10px;
    padding: 12px; margin-bottom: 12px;
  }
  .vote-stack { display: flex; flex-direction: column; gap: 8px; margin-top: 10px; }
  .vote-btn {
    padding: 12px 14px; border-radius: 10px; font-size: 14px; font-weight: 700;
    border: 2px solid var(--border); background: #19222f; color: var(--text);
    cursor: pointer; text-align: left; transition: all 0.15s;
  }
  .vote-btn:hover { border-color: var(--accent); background: #223044; }
  .vote-btn small { display: block; font-weight: 400; color: var(--muted); font-size: 12px; margin-top: 2px; }

  .reveal-banner {
    padding: 12px; border-radius: 10px; margin-bottom: 12px; font-size: 13px;
  }
  .reveal-banner.win { background: rgba(34,197,94,0.16); border: 1px solid var(--green); }
  .reveal-banner.same { background: rgba(245,158,11,0.15); border: 1px solid var(--amber); }
  .reveal-banner.unsure { background: rgba(148,163,184,0.14); border: 1px solid #64748b; }
  .reveal-banner strong { font-size: 15px; display: block; margin-bottom: 4px; }

  .chips { display: flex; flex-wrap: wrap; gap: 6px; margin: 8px 0 10px; }
  .chip {
    padding: 6px 10px; border-radius: 999px; font-size: 12px; font-weight: 600;
    border: 1px solid var(--border); background: #141b25; color: var(--muted); cursor: pointer;
  }
  .chip.on { background: rgba(56,189,248,0.22); border-color: var(--accent); color: #e0f2fe; }

  textarea, input[type="text"] {
    width: 100%; background: #10161f; color: var(--text);
    border: 1px solid var(--border); border-radius: 8px; padding: 8px 10px;
    font-family: inherit; font-size: 13px;
  }
  textarea { min-height: 70px; resize: vertical; }
  .nav-row { display: flex; justify-content: space-between; gap: 8px; margin-top: 12px; }
  .hint { font-size: 11px; color: var(--muted); margin-top: 8px; }
  .player-pill {
    font-size: 12px; padding: 4px 10px; border-radius: 999px;
    background: rgba(56,189,248,0.14); border: 1px solid rgba(56,189,248,0.35);
    color: #bae6fd; cursor: pointer;
  }
  .player-row { display: flex; gap: 8px; flex-wrap: wrap; align-items: center; margin: 10px 0 14px; }

  .modal-bg {
    position: fixed; inset: 0; background: rgba(5,9,14,0.84); display: none;
    align-items: center; justify-content: center; padding: 16px; z-index: 50;
  }
  .modal-bg.open { display: flex; }
  .modal {
    background: var(--panel); border: 1px solid var(--border); border-radius: 14px;
    max-width: 720px; width: 100%; max-height: 90vh; overflow-y: auto; padding: 22px;
  }
  .modal h2 { margin-top: 0; }
  .stat-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; margin: 14px 0; }
  .stat { background: var(--panel2); border: 1px solid var(--border); border-radius: 10px; padding: 12px; text-align: center; }
  .stat .n { font-size: 26px; font-weight: 800; }
  .stat .l { font-size: 12px; color: var(--muted); }
  pre.export-box {
    background: #0b1017; border: 1px solid var(--border); border-radius: 8px;
    padding: 12px; font-size: 12px; white-space: pre-wrap; max-height: 260px; overflow-y: auto;
  }
</style>
</head>
<body>

<header>
  <div>
    <h1>Human Eyes vs. AI — Lamella Visual Mysteries</h1>
    <div class="sub">12 hard cases our best AI judge still gets wrong &middot; Zero jargon, pure visual clues</div>
  </div>
  <div class="progress-wrap">
    <span class="player-pill" id="playerPill" onclick="openHelp()" title="Change player name">Player: ?</span>
    <div class="dots" id="dots"></div>
    <button class="btn sm" onclick="openHelp()">How it works</button>
    <button class="btn primary sm" onclick="openSummary()">Finish &amp; Share</button>
  </div>
</header>

<div class="legend">
  <strong style="color:#eef3f9">Materials:</strong>
  <span class="swatch"><i style="background:rgba(120,130,145,0.45)"></i>Background</span>
  <span class="swatch"><i style="background:rgb(56,189,248)"></i>Platinum cap</span>
  <span class="swatch"><i style="background:rgb(34,197,94)"></i>Lamella slab</span>
  <span class="swatch"><i style="background:rgb(239,68,68)"></i>Crack</span>
  <span class="swatch"><i style="background:rgb(245,158,11)"></i>Vacuum</span>
  <span style="margin-left:auto">Keys: <b>1-5</b> views &middot; <b>Space</b> flip A/B &middot; <b>B</b> brighten &middot; <b>O</b> outlines &middot; <b>&larr;/&rarr;</b> prev/next</span>
</div>

<main>
  <section class="viewer-card">
    <div class="toolbar">
      <div class="seg" id="modeBtns">
        <button class="btn sm" data-mode="photo" onclick="setMode('photo')">1. Photo</button>
        <button class="btn sm" data-mode="A" onclick="setMode('A')">2. Option A</button>
        <button class="btn sm" data-mode="B" onclick="setMode('B')">3. Option B</button>
        <button class="btn sm" data-mode="flicker" onclick="setMode('flicker')">4. Flicker A &harr; B</button>
        <button class="btn sm" data-mode="diff" onclick="setMode('diff')">5. Differences</button>
      </div>
      <div class="seg">
        <button class="btn sm" id="btnBoost" onclick="toggleBoost()">Boost darks</button>
        <button class="btn sm" id="btnOutline" onclick="toggleOutline()">Outlines only</button>
        <button class="btn sm" onclick="stepZoom(0.75)" title="Zoom in">+</button>
        <button class="btn sm" onclick="stepZoom(1.33)" title="Zoom out">&minus;</button>
        <label style="font-size:12px;color:var(--muted);display:flex;align-items:center;gap:6px">
          Opacity <input id="opacitySlider" type="range" min="15" max="90" value="48" style="width:68px" oninput="render()">
        </label>
      </div>
    </div>

    <div class="stage-wrap" id="stageWrap">
      <canvas id="stage"></canvas>
      <div class="badge-float" id="viewBadge">Loading...</div>
      <div class="hover-tip" id="hoverTip">Hover or tap image to see what Option A and Option B call that pixel</div>
      <div class="mini-wrap" title="Click to see the whole image" onclick="zoomFull()">
        <canvas id="mini"></canvas>
      </div>
    </div>

    <div class="spots-bar" id="spotsBar"></div>
  </section>

  <aside class="side-card">
    <h2 id="caseTitle">Mystery 1 of 12</h2>
    <div class="meta-line" id="caseMeta"></div>

    <div id="stageBlind">
      <div class="box">
        <strong style="font-size:14px">Step 1 — Blind look</strong>
        <p style="margin:6px 0 0;font-size:13px;color:var(--muted)">
          We zoomed straight into the biggest spot where two outlines disagree.
          Use <b>Flicker A &harr; B</b> or <b>Photo</b> to compare them against the real microscope image.
          Hover/tap any spot to see what A and B call it.
        </p>
        <div class="vote-stack">
          <button class="vote-btn" onclick="castVote('A')">
            Option A matches the photo better
            <small>Press if Option A's boundary / material looks right to your eyes</small>
          </button>
          <button class="vote-btn" onclick="castVote('B')">
            Option B matches the photo better
            <small>Press if Option B's boundary / material looks right to your eyes</small>
          </button>
          <button class="vote-btn" onclick="castVote('unsure')">
            Honestly can't tell (too subtle / invisible)
            <small>Totally fine! Knowing which cases even humans can't solve is huge.</small>
          </button>
        </div>
      </div>
    </div>

    <div id="stageReveal" style="display:none">
      <div class="reveal-banner" id="revealBanner"></div>

      <div class="box">
        <strong style="font-size:13px">What fooled the AI here:</strong>
        <p id="aiWhy" style="margin:5px 0 0;font-size:13px;color:var(--muted)"></p>
      </div>

      <div class="box">
        <strong style="font-size:13px" id="cluePrompt">Step 2 — What did your eyes notice?</strong>
        <div class="chips" id="clueChips"></div>
        <textarea id="noteBox" placeholder="In 1 plain sentence: what visual clue gave it away? (e.g. 'The dark strip at the bottom is clearly shadow, not vacuum')" oninput="saveNote()"></textarea>
        <div style="display:flex;justify-content:space-between;align-items:center;margin-top:8px">
          <button class="btn sm" onclick="resetVote()">Change my vote</button>
          <span style="font-size:11px;color:var(--muted)">Saved automatically</span>
        </div>
      </div>
    </div>

    <div class="nav-row">
      <button class="btn" onclick="go(cur - 1)">&larr; Previous</button>
      <button class="btn primary" onclick="nextOrFinish()" id="btnNext">Next mystery &rarr;</button>
    </div>
    <div class="hint">
      Tip: Scroll wheel or +/&minus; zooms, drag pans around, double-click resets to Spot 1.
    </div>
  </aside>
</main>

<!-- Welcome / Player Modal -->
<div class="modal-bg" id="helpModal">
  <div class="modal">
    <h2>Human Eyes vs. AI — Team Challenge (10 min)</h2>
    <p>No technical jargon needed! Our newest AI judge (<b>Judge v6</b>) gets 44 of 65 images right on Fred's look set. Its remaining misses come from just <b>10 milling series</b> — turned into these <b>12 blind visual mysteries</b>.</p>
    <div style="margin:12px 0 6px;font-weight:700;font-size:13px">Who's playing?</div>
    <div class="player-row" id="playerBtns">
      <button class="btn sm" onclick="setPlayer('Fred')">Fred</button>
      <button class="btn sm" onclick="setPlayer('Will')">Will</button>
      <button class="btn sm" onclick="setPlayer('Yoel')">Yoel</button>
      <button class="btn sm" onclick="setPlayer('Giorgia')">Giorgia</button>
      <input type="text" id="customName" placeholder="Or type another name..." style="width:170px;padding:5px 9px" oninput="setPlayer(this.value, true)">
    </div>
    <ol style="padding-left:20px;line-height:1.65;font-size:14px">
      <li><b>Blind look:</b> Each mystery zooms straight to the biggest disagreement spot, shuffled as <b>Option A</b> vs <b>Option B</b>. Pick which fits the real microscope photo better (or <i>Can't tell</i>).</li>
      <li><b>Instant reveal:</b> See if you beat the AI and what fooled it, then tap 1&ndash;2 plain-English visual clues + a 1-sentence note.</li>
      <li><b>Share with the team:</b> Click <b>Finish &amp; Share</b> and paste your scorecard into <b>Slack #b4</b> (or drop it to your agent for <code>docs/notes/2026-12-16-human-vs-ai-lamella-puzzles.md</code>).</li>
    </ol>
    <p style="font-size:12px;color:var(--muted)"><b>Double win:</b> Your visual clues show us what rules to build next, AND your blind votes give the team real human-validation numbers for the write-up!</p>
    <div style="text-align:right;margin-top:14px">
      <button class="btn primary" onclick="closeModal('helpModal')">Start Mystery 1</button>
    </div>
  </div>
</div>

<!-- Summary / Export Modal -->
<div class="modal-bg" id="summaryModal">
  <div class="modal">
    <h2 id="summaryTitle">Human vs. AI Scorecard</h2>
    <div class="stat-grid" id="statGrid"></div>
    <p style="font-size:13px;color:var(--muted)">Paste this short report into <b>Slack #b4</b> or hand it to your AI agent to add to <code>docs/notes/2026-12-16-human-vs-ai-lamella-puzzles.md</code>.</p>
    <pre class="export-box" id="exportText"></pre>
    <div style="display:flex;gap:10px;justify-content:flex-end;margin-top:12px;flex-wrap:wrap">
      <button class="btn" onclick="downloadJson()">Download answers.json</button>
      <button class="btn primary" id="copyBtn" onclick="copyReport()">Copy report for Slack / chat</button>
      <button class="btn" onclick="closeModal('summaryModal')">Close</button>
    </div>
  </div>
</div>

<script>
const MODE = "__MODE__"; // "live" (uses /data/fibsem/) or "offline" (embedded data URIs)
const PUZZLES = __PUZZLES_JSON__;
const CLUE_OPTIONS = [
  "Clear edge / line in the photo",
  "Dark shadow fooled the AI",
  "Texture / grain looks different",
  "Real crack inside the slab",
  "Weird bump, jaggy bite, or wrong shape",
  "Detached / floating piece",
  "Wrong position (top / bottom / Pt side)",
  "Faint line continues straight",
  "Proofread mask itself looks slightly off"
];
const CLASS_NAMES = ["Background", "Platinum cap", "Lamella slab", "Crack", "Vacuum"];
const COLORS = [
  [120, 130, 145, 0],
  [56, 189, 248, 255],
  [34, 197, 94, 255],
  [239, 68, 68, 255],
  [245, 158, 11, 255],
];

const STORAGE_KEY = "team_lamella_visual_puzzles_v1";
const PLAYER_KEY = "team_lamella_visual_puzzles_player";
let state = loadState();
let playerName = localStorage.getItem(PLAYER_KEY) || "";
let cur = 0;
let mode = "flicker";
let boost = false;
let outlineOnly = false;
let flickerSide = "A";
let flickerTimer = null;

let view = { x: 0, y: 0, w: __W__, h: __H__ };
let dragging = false, dragStart = null;
const cache = {};
let activeAssets = null;

function loadState() {
  try { return JSON.parse(localStorage.getItem(STORAGE_KEY) || "{}"); } catch { return {}; }
}
function saveState() {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
  renderDots();
}
function rec(id) {
  if (!state[id]) state[id] = { vote: null, clues: [], note: "" };
  return state[id];
}
function setPlayer(name, fromInput) {
  playerName = (name || "").trim();
  localStorage.setItem(PLAYER_KEY, playerName);
  updatePlayerUI(fromInput);
}
function updatePlayerUI(skipInput) {
  document.getElementById("playerPill").textContent = "Player: " + (playerName || "Pick name");
  document.querySelectorAll("#playerBtns button").forEach(b => {
    b.classList.toggle("active", b.textContent === playerName);
  });
  if (!skipInput) {
    const inp = document.getElementById("customName");
    if (!["Fred","Will","Yoel","Giorgia",""].includes(playerName)) inp.value = playerName;
    else inp.value = "";
  }
}

function outcomeOf(p, r) {
  if (!r || !r.vote) return null;
  if (r.vote === "unsure") return "unsure";
  return r.vote === p.truth_side ? "win" : "same";
}

function renderDots() {
  const el = document.getElementById("dots");
  el.innerHTML = "";
  PUZZLES.forEach((p, idx) => {
    const d = document.createElement("div");
    const out = outcomeOf(p, state[p.id]);
    d.className = "dot" + (idx === cur ? " active" : "") + (out ? " " + out : "");
    d.textContent = idx + 1;
    d.title = `Mystery ${idx + 1}: ${p.sequence} (${p.bits}-bit)`;
    d.onclick = () => go(idx);
    el.appendChild(d);
  });
}

function loadImage(src) {
  return new Promise((res, rej) => {
    const img = new Image();
    img.crossOrigin = "anonymous";
    img.onload = () => res(img);
    img.onerror = () => rej(new Error("Failed to load " + src));
    img.src = src;
  });
}

function makeBoostCanvas(img) {
  // Fast in-browser gamma + contrast boost for dim / 16-bit images
  const w = img.width, h = img.height;
  const c = document.createElement("canvas");
  c.width = w; c.height = h;
  const ctx = c.getContext("2d", { willReadFrequently: true });
  ctx.drawImage(img, 0, 0);
  const im = ctx.getImageData(0, 0, w, h);
  const d = im.data;
  // Find 1st and 99th percentile on luminance
  const hist = new Uint32Array(256);
  const n = w * h;
  for (let i = 0; i < d.length; i += 4) hist[d[i]]++;
  let lo = 0, hi = 255, acc = 0;
  for (let v = 0; v < 256; v++) { acc += hist[v]; if (acc >= n * 0.01) { lo = v; break; } }
  acc = 0;
  for (let v = 255; v >= 0; v--) { acc += hist[v]; if (acc >= n * 0.01) { hi = v; break; } }
  const span = Math.max(hi - lo, 8);
  const lut = new Uint8Array(256);
  for (let v = 0; v < 256; v++) {
    let x = Math.max(0, Math.min(1, (v - lo) / span));
    // Strong dark-lifting gamma curve (0.52) so dim details jump out clearly
    x = Math.pow(x, 0.52);
    lut[v] = Math.round(x * 255);
  }
  for (let i = 0; i < d.length; i += 4) {
    const g = lut[d[i]];
    d[i] = g; d[i + 1] = g; d[i + 2] = g;
  }
  ctx.putImageData(im, 0, 0);
  return c;
}

function decodeSingleMask(img) {
  const c = document.createElement("canvas");
  c.width = img.width; c.height = img.height;
  const ctx = c.getContext("2d", { willReadFrequently: true });
  ctx.drawImage(img, 0, 0);
  const d = ctx.getImageData(0, 0, c.width, c.height).data;
  const arr = new Uint8Array(c.width * c.height);
  for (let i = 0; i < arr.length; i++) arr[i] = Math.min(4, Math.round(d[i * 4] / 50));
  return arr;
}

function decodeStackedSlots(stackImg, w, h, slotA, slotB) {
  const c = document.createElement("canvas");
  c.width = w; c.height = 4 * h;
  const ctx = c.getContext("2d", { willReadFrequently: true });
  ctx.drawImage(stackImg, 0, 0);
  const px = ctx.getImageData(0, 0, w, 4 * h).data;
  const size = w * h;
  const extract = (s) => {
    const a = new Uint8Array(size);
    for (let i = 0, j = s * size * 4; i < size; i++, j += 4) a[i] = Math.min(4, Math.round(px[j] / 50));
    return a;
  };
  return [extract(slotA), extract(slotB)];
}

function buildOverlayCanvas(maskArr, w, h, outline) {
  const c = document.createElement("canvas");
  c.width = w; c.height = h;
  const ctx = c.getContext("2d");
  const imgData = ctx.createImageData(w, h);
  const out = imgData.data;
  for (let y = 0; y < h; y++) {
    for (let x = 0; x < w; x++) {
      const i = y * w + x;
      const v = maskArr[i];
      const isEdge =
        (x > 0 && maskArr[i - 1] !== v) || (x + 1 < w && maskArr[i + 1] !== v) ||
        (y > 0 && maskArr[i - w] !== v) || (y + 1 < h && maskArr[i + w] !== v);
      if (v === 0 && !isEdge) continue;
      let col = COLORS[v];
      if (v === 0 && isEdge) {
        const nb = (x > 0 && maskArr[i - 1]) || (x + 1 < w && maskArr[i + 1]) || (y > 0 && maskArr[i - w]) || (y + 1 < h && maskArr[i + w]) || 0;
        col = COLORS[nb];
      }
      const p4 = i * 4;
      if (isEdge) {
        out[p4] = col[0]; out[p4 + 1] = col[1]; out[p4 + 2] = col[2]; out[p4 + 3] = 245;
      } else if (!outline && v > 0) {
        out[p4] = col[0]; out[p4 + 1] = col[1]; out[p4 + 2] = col[2]; out[p4 + 3] = 155;
      }
    }
  }
  ctx.putImageData(imgData, 0, 0);
  return c;
}

function buildDiffCanvas(maskA, maskB, w, h) {
  const c = document.createElement("canvas");
  c.width = w; c.height = h;
  const ctx = c.getContext("2d");
  const imgData = ctx.createImageData(w, h);
  const out = imgData.data;
  for (let i = 0; i < w * h; i++) {
    const p4 = i * 4;
    if (maskA[i] !== maskB[i]) {
      out[p4] = 244; out[p4 + 1] = 63; out[p4 + 2] = 94; out[p4 + 3] = 220;
    } else {
      out[p4] = 0; out[p4 + 1] = 0; out[p4 + 2] = 0; out[p4 + 3] = 95;
    }
  }
  ctx.putImageData(imgData, 0, 0);
  return c;
}

async function getAssets(p) {
  if (cache[p.id]) return cache[p.id];
  let w, h, imgNorm, imgBoost, arrA, arrB;
  if (MODE === "live") {
    const [img, stack] = await Promise.all([
      loadImage(`/data/fibsem/images/${p.id}.webp`),
      loadImage(`/data/fibsem/labels/${p.id}.png`),
    ]);
    w = img.width; h = img.height;
    imgNorm = img;
    imgBoost = makeBoostCanvas(img);
    [arrA, arrB] = decodeStackedSlots(stack, w, h, p.slot_A, p.slot_B);
  } else {
    const [iN, iB, iMA, iMB] = await Promise.all([
      loadImage(p.img_norm), loadImage(p.img_boost), loadImage(p.mask_A), loadImage(p.mask_B)
    ]);
    w = iN.width; h = iN.height;
    imgNorm = iN; imgBoost = iB;
    arrA = decodeSingleMask(iMA); arrB = decodeSingleMask(iMB);
  }
  const assets = {
    w, h, imgNorm, imgBoost, arrA, arrB,
    ovA_fill: buildOverlayCanvas(arrA, w, h, false),
    ovB_fill: buildOverlayCanvas(arrB, w, h, false),
    ovA_line: buildOverlayCanvas(arrA, w, h, true),
    ovB_line: buildOverlayCanvas(arrB, w, h, true),
    diffOv: buildDiffCanvas(arrA, arrB, w, h),
  };
  cache[p.id] = assets;
  return assets;
}

async function go(idx) {
  if (idx < 0 || idx >= PUZZLES.length) return;
  cur = idx;
  const p = PUZZLES[cur];
  document.getElementById("viewBadge").textContent = "Loading photo...";
  updateUI();
  try {
    activeAssets = await getAssets(p);
  } catch (err) {
    document.getElementById("viewBadge").textContent = "Error loading image: " + err.message;
    return;
  }
  boost = (p.bits === 16);
  document.getElementById("btnBoost").classList.toggle("active", boost);
  if (p.spots && p.spots.length) zoomToBox(p.spots[0].box);
  else zoomFull();
  render();
  // Preload next image smoothly in background
  if (cur + 1 < PUZZLES.length) getAssets(PUZZLES[cur + 1]).catch(() => {});
}

function zoomToBox(b) {
  const [x0, y0, x1, y1] = b;
  view = { x: x0, y: y0, w: Math.max(40, x1 - x0), h: Math.max(30, y1 - y0) };
  render();
}
function zoomFull() {
  if (!activeAssets) return;
  view = { x: 0, y: 0, w: activeAssets.w, h: activeAssets.h };
  render();
}
function stepZoom(factor) {
  if (!activeAssets) return;
  const cx = view.x + view.w * 0.5, cy = view.y + view.h * 0.5;
  const nw = Math.max(60, Math.min(activeAssets.w, view.w * factor));
  const nh = nw * (activeAssets.h / activeAssets.w);
  view.w = nw; view.h = nh;
  view.x = Math.max(0, Math.min(activeAssets.w - nw, cx - nw * 0.5));
  view.y = Math.max(0, Math.min(activeAssets.h - nh, cy - nh * 0.5));
  render();
}

function setMode(m) {
  mode = m;
  document.querySelectorAll("#modeBtns button").forEach(b => b.classList.toggle("active", b.dataset.mode === m));
  if (flickerTimer) { clearInterval(flickerTimer); flickerTimer = null; }
  if (mode === "flicker") {
    flickerSide = "A";
    flickerTimer = setInterval(() => {
      flickerSide = flickerSide === "A" ? "B" : "A";
      render();
    }, 600);
  }
  render();
}
function toggleBoost() {
  boost = !boost;
  document.getElementById("btnBoost").classList.toggle("active", boost);
  render();
}
function toggleOutline() {
  outlineOnly = !outlineOnly;
  document.getElementById("btnOutline").classList.toggle("active", outlineOnly);
  render();
}

function render() {
  if (!activeAssets) return;
  const a = activeAssets;
  const stage = document.getElementById("stage");
  const rect = stage.getBoundingClientRect();
  const dpr = Math.min(window.devicePixelRatio || 1, 2);
  const cw = Math.max(300, Math.round(rect.width * dpr));
  const ch = Math.max(200, Math.round(rect.height * dpr));
  if (stage.width !== cw || stage.height !== ch) { stage.width = cw; stage.height = ch; }
  const ctx = stage.getContext("2d");
  ctx.imageSmoothingEnabled = view.w > 220;

  const bg = boost ? a.imgBoost : a.imgNorm;
  ctx.clearRect(0, 0, cw, ch);
  ctx.drawImage(bg, view.x, view.y, view.w, view.h, 0, 0, cw, ch);

  const alpha = parseInt(document.getElementById("opacitySlider").value, 10) / 100;
  let badge = "Photo only";
  const side = mode === "flicker" ? flickerSide : mode;
  if (side === "A" || side === "B") {
    ctx.save();
    ctx.globalAlpha = outlineOnly ? 0.95 : alpha;
    const ov = side === "A"
      ? (outlineOnly ? a.ovA_line : a.ovA_fill)
      : (outlineOnly ? a.ovB_line : a.ovB_fill);
    ctx.drawImage(ov, view.x, view.y, view.w, view.h, 0, 0, cw, ch);
    ctx.restore();
    badge = (mode === "flicker" ? "Flicker: " : "") + "Option " + side;
    const p = PUZZLES[cur], r = state[p.id];
    if (r && r.vote) badge += (side === p.truth_side ? " (Proofread)" : " (AI's wrong pick)");
  } else if (mode === "diff") {
    ctx.save();
    ctx.globalAlpha = 0.88;
    ctx.drawImage(a.diffOv, view.x, view.y, view.w, view.h, 0, 0, cw, ch);
    ctx.restore();
    badge = "Differences only (pink = A and B disagree)";
  }
  document.getElementById("viewBadge").textContent = badge;

  const mini = document.getElementById("mini");
  mini.width = 150; mini.height = 100;
  const mctx = mini.getContext("2d");
  mctx.drawImage(bg, 0, 0, 150, 100);
  mctx.strokeStyle = "#38bdf8";
  mctx.lineWidth = 2;
  mctx.strokeRect(
    view.x / a.w * 150, view.y / a.h * 100,
    view.w / a.w * 150, view.h / a.h * 100
  );
}

function updateUI() {
  const p = PUZZLES[cur];
  const r = rec(p.id);
  renderDots();
  document.getElementById("caseTitle").textContent = `Mystery ${cur + 1} of ${PUZZLES.length}`;
  document.getElementById("caseMeta").textContent =
    `Series ${p.sequence} · ${p.bits}-bit microscope photo · ${p.diff_pct}% of pixels differ` +
    (p.broke_v5 ? " · New AI slipped here" : "");

  const bar = document.getElementById("spotsBar");
  bar.innerHTML = `<span class="lbl">Jump to spot:</span>`;
  (p.spots || []).forEach((s) => {
    const b = document.createElement("button");
    b.className = "btn sm";
    b.textContent = `${s.title}: ${s.label}`;
    b.onclick = () => zoomToBox(s.box);
    bar.appendChild(b);
  });
  const fullBtn = document.createElement("button");
  fullBtn.className = "btn sm";
  fullBtn.textContent = "Whole image";
  fullBtn.onclick = zoomFull;
  bar.appendChild(fullBtn);

  const blind = document.getElementById("stageBlind");
  const rev = document.getElementById("stageReveal");
  if (!r.vote) {
    blind.style.display = "block";
    rev.style.display = "none";
  } else {
    blind.style.display = "none";
    rev.style.display = "block";
    const out = outcomeOf(p, r);
    const banner = document.getElementById("revealBanner");
    banner.className = "reveal-banner " + out;
    if (out === "win") {
      banner.innerHTML = `<strong>You beat the AI!</strong> Option ${p.truth_side} was the human-proofread mask. The AI mistakenly picked Option ${p.truth_side === "A" ? "B" : "A"}.`;
      document.getElementById("cluePrompt").textContent = "Step 2 — You beat the AI! What gave it away to your eyes?";
    } else if (out === "same") {
      banner.innerHTML = `<strong>You and the AI picked the same one.</strong> Option ${p.truth_side} was actually the human-proofread mask — this one fools human eyes too!`;
      document.getElementById("cluePrompt").textContent = "Optional — Why did Option " + r.vote + " look better to you (or did the proofread mask look off)?";
    } else {
      banner.innerHTML = `<strong>Marked too subtle to tell.</strong> For reference, Option ${p.truth_side} was the human-proofread mask. Great to know this is near the human limit!`;
      document.getElementById("cluePrompt").textContent = "Optional — Any quick note on why it's hard to tell?";
    }
    document.getElementById("aiWhy").textContent = p.why_plain;

    const chips = document.getElementById("clueChips");
    chips.innerHTML = "";
    CLUE_OPTIONS.forEach(txt => {
      const c = document.createElement("button");
      c.className = "chip" + (r.clues.includes(txt) ? " on" : "");
      c.textContent = txt;
      c.onclick = () => {
        if (r.clues.includes(txt)) r.clues = r.clues.filter(x => x !== txt);
        else r.clues.push(txt);
        saveState();
        c.classList.toggle("on");
      };
      chips.appendChild(c);
    });
    document.getElementById("noteBox").value = r.note || "";
  }

  document.getElementById("btnNext").textContent =
    cur === PUZZLES.length - 1 ? "Finish & Share →" : "Next mystery →";
}

function castVote(v) {
  const p = PUZZLES[cur];
  const r = rec(p.id);
  r.vote = v;
  r.timestamp = new Date().toISOString();
  saveState();
  updateUI();
  render();
}
function resetVote() {
  const p = PUZZLES[cur];
  rec(p.id).vote = null;
  saveState();
  updateUI();
  render();
}
function saveNote() {
  const p = PUZZLES[cur];
  rec(p.id).note = document.getElementById("noteBox").value;
  saveState();
}
function nextOrFinish() {
  if (cur < PUZZLES.length - 1) go(cur + 1);
  else openSummary();
}

// Mouse & touch pan/zoom + pixel inspector
const stageEl = document.getElementById("stage");
function clientToImg(cx, cy) {
  const rect = stageEl.getBoundingClientRect();
  const fx = (cx - rect.left) / rect.width;
  const fy = (cy - rect.top) / rect.height;
  return { ix: view.x + fx * view.w, iy: view.y + fy * view.h, fx, fy };
}
function updateHoverTip(cx, cy) {
  if (!activeAssets) return;
  const { ix, iy } = clientToImg(cx, cy);
  const px = Math.max(0, Math.min(activeAssets.w - 1, Math.floor(ix)));
  const py = Math.max(0, Math.min(activeAssets.h - 1, Math.floor(iy)));
  const cA = activeAssets.arrA[py * activeAssets.w + px];
  const cB = activeAssets.arrB[py * activeAssets.w + px];
  const tip = document.getElementById("hoverTip");
  if (cA === cB) {
    tip.innerHTML = `Here both A &amp; B agree: <b>${CLASS_NAMES[cA]}</b>`;
  } else {
    tip.innerHTML = `<span style="color:#fda4af">Disagree here:</span> Option A = <b>${CLASS_NAMES[cA]}</b> &nbsp;|&nbsp; Option B = <b>${CLASS_NAMES[cB]}</b>`;
  }
}
stageEl.addEventListener("pointerdown", e => {
  stageEl.setPointerCapture(e.pointerId);
  dragging = true;
  dragStart = { cx: e.clientX, cy: e.clientY, vx: view.x, vy: view.y };
  updateHoverTip(e.clientX, e.clientY);
});
stageEl.addEventListener("pointermove", e => {
  if (!activeAssets) return;
  if (dragging && dragStart) {
    const rect = stageEl.getBoundingClientRect();
    const dx = (e.clientX - dragStart.cx) / rect.width * view.w;
    const dy = (e.clientY - dragStart.cy) / rect.height * view.h;
    view.x = Math.max(0, Math.min(activeAssets.w - view.w, dragStart.vx - dx));
    view.y = Math.max(0, Math.min(activeAssets.h - view.h, dragStart.vy - dy));
    render();
    return;
  }
  updateHoverTip(e.clientX, e.clientY);
});
stageEl.addEventListener("pointerup", () => { dragging = false; dragStart = null; });
stageEl.addEventListener("pointercancel", () => { dragging = false; dragStart = null; });
stageEl.addEventListener("wheel", e => {
  if (!activeAssets) return;
  e.preventDefault();
  const { ix, iy, fx, fy } = clientToImg(e.clientX, e.clientY);
  const factor = e.deltaY > 0 ? 1.22 : 0.82;
  const nw = Math.max(60, Math.min(activeAssets.w, view.w * factor));
  const nh = nw * (activeAssets.h / activeAssets.w);
  view.w = nw; view.h = nh;
  view.x = Math.max(0, Math.min(activeAssets.w - nw, ix - fx * nw));
  view.y = Math.max(0, Math.min(activeAssets.h - nh, iy - fy * nh));
  render();
}, { passive: false });
stageEl.addEventListener("dblclick", () => {
  const p = PUZZLES[cur];
  if (p.spots && p.spots.length) zoomToBox(p.spots[0].box);
  else zoomFull();
});

window.addEventListener("keydown", e => {
  if (e.target.tagName === "TEXTAREA" || e.target.tagName === "INPUT") return;
  if (e.key === "1") setMode("photo");
  else if (e.key === "2") setMode("A");
  else if (e.key === "3") setMode("B");
  else if (e.key === "4") setMode("flicker");
  else if (e.key === "5") setMode("diff");
  else if (e.key === " ") { e.preventDefault(); setMode(mode === "A" ? "B" : "A"); }
  else if (e.key.toLowerCase() === "b") toggleBoost();
  else if (e.key.toLowerCase() === "o") toggleOutline();
  else if (e.key === "ArrowRight") go(cur + 1);
  else if (e.key === "ArrowLeft") go(cur - 1);
});

function buildReport() {
  let wins = 0, same = 0, unsure = 0, answered = 0;
  const clueCounts = {};
  const lines = [];
  const who = playerName || "Anonymous";
  PUZZLES.forEach((p, idx) => {
    const r = state[p.id];
    const out = outcomeOf(p, r);
    if (!out) {
      lines.push(`- Mystery ${idx + 1} (${p.id}, ${p.sequence}, ${p.bits}-bit): [not answered yet]`);
      return;
    }
    answered++;
    if (out === "win") wins++;
    else if (out === "same") same++;
    else unsure++;
    (r.clues || []).forEach(c => clueCounts[c] = (clueCounts[c] || 0) + 1);
    const tag = out === "win" ? "HUMAN BEAT AI" : out === "same" ? "SAME AS AI" : "CAN'T TELL";
    const clues = (r.clues && r.clues.length) ? ` | Clues: ${r.clues.join("; ")}` : "";
    const note = r.note ? ` | Note: "${r.note.trim()}"` : "";
    lines.push(`- Mystery ${idx + 1} (${p.id}, ${p.sequence}, ${p.bits}-bit, AI picked ${p.ai_role}): **${tag}**${clues}${note}`);
  });
  const topClues = Object.entries(clueCounts).sort((a, b) => b[1] - a[1]).map(([k, v]) => `${k} (${v}x)`).join(", ");
  const header = [
    `### ${who}'s Blind Visual Review — 12 Lamella Judge v6 Mysteries (look half)`,
    `Answered: ${answered}/${PUZZLES.length} | Beat AI: ${wins} | Same as AI: ${same} | Can't tell: ${unsure}`,
    topClues ? `Top visual clues: ${topClues}` : "",
    "",
    ...lines
  ].filter(Boolean).join("\n");
  return { wins, same, unsure, answered, text: header };
}

function openHelp() { updatePlayerUI(); document.getElementById("helpModal").classList.add("open"); }
function closeModal(id) { document.getElementById(id).classList.remove("open"); }
function openSummary() {
  const rep = buildReport();
  const who = playerName ? `${playerName}'s ` : "";
  document.getElementById("summaryTitle").textContent = `${who}Human vs. AI Scorecard`;
  document.getElementById("statGrid").innerHTML = `
    <div class="stat"><div class="n" style="color:var(--green)">${rep.wins}</div><div class="l">Beat the AI</div></div>
    <div class="stat"><div class="n" style="color:var(--amber)">${rep.same}</div><div class="l">Fooled human too</div></div>
    <div class="stat"><div class="n" style="color:#94a3b8">${rep.unsure}</div><div class="l">Too subtle to tell</div></div>
  `;
  document.getElementById("exportText").textContent = rep.text;
  document.getElementById("summaryModal").classList.add("open");
}

function copyReport() {
  const txt = document.getElementById("exportText").textContent;
  navigator.clipboard.writeText(txt).then(() => {
    const b = document.getElementById("copyBtn");
    b.textContent = "Copied! Paste in Slack #b4 or chat";
    setTimeout(() => b.textContent = "Copy report for Slack / chat", 2400);
  });
}

function downloadJson() {
  const who = (playerName || "player").toLowerCase().replace(/[^a-z0-9]+/g, "_");
  const payload = {
    player: playerName || "Anonymous",
    created: new Date().toISOString(),
    puzzles: PUZZLES.map(p => ({
      id: p.id, sequence: p.sequence, bits: p.bits, ai_role: p.ai_role, truth_side: p.truth_side,
      response: state[p.id] || null
    }))
  };
  const blob = new Blob([JSON.stringify(payload, null, 2)], { type: "application/json" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = `lamella_puzzles_${who}.json`;
  a.click();
}

updatePlayerUI();
setMode("flicker");
go(0);
if (Object.keys(state).length === 0 || !playerName) openHelp();
</script>
</body>
</html>
"""


def _write_and_verify(out_file: pathlib.Path, mode: str, puzzles: list[dict], w: int, h: int, look_ids: set, check_ids: set, holdout_ids: set):
    out_file.parent.mkdir(parents=True, exist_ok=True)
    html = (
        HTML_TEMPLATE.replace("__MODE__", mode)
        .replace("__PUZZLES_JSON__", json.dumps(puzzles))
        .replace("__W__", str(w))
        .replace("__H__", str(h))
    )
    out_file.write_text(html, encoding="utf-8")

    found_ids = set(re.findall(r"img_\d{4}", html))
    assert found_ids <= look_ids, f"LEAKAGE DETECTED in {out_file}: {found_ids - look_ids}"
    assert not (found_ids & check_ids), f"CHECK HALF LEAK in {out_file}!"
    assert not (found_ids & holdout_ids), f"HOLDOUT LEAK in {out_file}!"
    kb = out_file.stat().st_size / 1024
    print(f"Wrote [{mode:7s}] {out_file} ({kb:.1f} KB) — leakage check PASSED ({len(found_ids)} look images).")


def main():
    half_map = {r["sequence"]: r["half"] for r in csv.DictReader(open(REPO / "workspaces/fred/failures/split.csv"))}
    split_file = json.loads((REPO / "shared/splits/lamella_split.json").read_text(encoding="utf-8"))
    holdout_ids = set(split_file["holdout"])
    seq_of = {iid: c["cluster_id"] for c in split_file["clusters"] for iid in c["ids"]}
    look_ids = sorted(iid for iid in split_file["dev"] if half_map.get(seq_of[iid]) == "look")
    check_ids = sorted(iid for iid in split_file["dev"] if half_map.get(seq_of[iid]) == "check")
    assert len(look_ids) == 65 and len(check_ids) == 67 and len(holdout_ids) == 37

    v6_rows = {
        r["image_id"]: r
        for r in json.loads((REPO / "workspaces/yoel/judge-audit/eval_v6_lamella.json").read_text(encoding="utf-8"))["lamella"]["per_image"]
    }
    v5_rows = {
        r["image_id"]: r
        for r in json.loads((REPO / "workspaces/yoel/judge-audit/baseline_lamella_multi.json").read_text(encoding="utf-8"))["lamella"]["per_image"]
    }
    data_rows = {r["image_id"]: r for r in csv.DictReader(open(DATA_ROOT / "data.csv"))}
    key_rows = {r["image_id"]: r for r in csv.DictReader(open(DATA_ROOT / "key.csv"))}

    diff_counts = {}
    for iid in look_ids:
        if v6_rows[iid]["p_first"]:
            continue
        row, krow = data_rows[iid], key_rows[iid]
        slots = ["A", "B", "C", "D"]
        roles = [krow[s] for s in slots]
        p_idx = roles.index("proofread")
        ms = [_read_tif(row[f"label_{s}"]) for s in slots]
        diff_counts[iid] = int(np.mean([(ms[i] != ms[p_idx]).sum() for i in range(4) if i != p_idx]))

    chosen = select_puzzle_images(look_ids, v6_rows, v5_rows, diff_counts)
    print(f"Building {len(chosen)} visual mysteries strictly from look half (65 imgs / 21 seqs):")

    rng = np.random.default_rng(20261216)
    offline_puzzles, live_puzzles = [], []
    for idx, (iid, seq, bits, broke_v5) in enumerate(chosen, 1):
        assert iid in look_ids and iid not in check_ids and iid not in holdout_ids
        row, krow = data_rows[iid], key_rows[iid]
        raw = _read_tif(row["image"])
        if raw.ndim == 3:
            raw = raw[..., 0]
        slots = ["A", "B", "C", "D"]
        roles = [krow[s] for s in slots]
        p_idx = roles.index("proofread")
        ms_raw = [_read_tif(row[f"label_{s}"]) for s in slots]

        pick_idx, _, adv_full = _v6_attribution(raw, ms_raw, p_idx)
        assert pick_idx != p_idx, f"Expected Judge v6 miss on {iid}, got hit!"

        truth_m = ms_raw[p_idx].astype(np.uint8)
        pick_m = ms_raw[pick_idx].astype(np.uint8)
        why_plain = _plain_english_why(truth_m, pick_m, bits, broke_v5)
        diff_pct = round(100.0 * float((truth_m != pick_m).mean()), 2)

        truth_side = "A" if rng.random() < 0.5 else "B"
        slot_A, slot_B = (p_idx, pick_idx) if truth_side == "A" else (pick_idx, p_idx)

        # Live web version (reads /data/fibsem/ at 768x512)
        live_puzzles.append(
            dict(
                id=iid,
                sequence=seq,
                bits=int(bits),
                broke_v5=bool(broke_v5),
                ai_role=roles[pick_idx],
                truth_side=truth_side,
                slot_A=int(slot_A),
                slot_B=int(slot_B),
                diff_pct=diff_pct,
                why_plain=why_plain,
                spots=_find_top_spots(truth_m, pick_m, adv_full, LIVE_W, LIVE_H),
            )
        )

        # Offline self-contained version (1024x682 embedded data URIs)
        img_norm = np.array(Image.fromarray(_stretch_normal(raw)).resize((OFFLINE_W, OFFLINE_H), Image.LANCZOS))
        img_boost = np.array(Image.fromarray(_stretch_boost(raw)).resize((OFFLINE_W, OFFLINE_H), Image.LANCZOS))
        m_truth_d = np.array(Image.fromarray(truth_m * 50).resize((OFFLINE_W, OFFLINE_H), Image.NEAREST))
        m_pick_d = np.array(Image.fromarray(pick_m * 50).resize((OFFLINE_W, OFFLINE_H), Image.NEAREST))
        mA, mB = (m_truth_d, m_pick_d) if truth_side == "A" else (m_pick_d, m_truth_d)
        offline_puzzles.append(
            dict(
                id=iid,
                sequence=seq,
                bits=int(bits),
                broke_v5=bool(broke_v5),
                ai_role=roles[pick_idx],
                truth_side=truth_side,
                diff_pct=diff_pct,
                why_plain=why_plain,
                spots=_find_top_spots(truth_m, pick_m, adv_full, OFFLINE_W, OFFLINE_H),
                img_norm=_to_data_uri_jpg(img_norm, quality=84),
                img_boost=_to_data_uri_jpg(img_boost, quality=84),
                mask_A=_to_data_uri_png(mA),
                mask_B=_to_data_uri_png(mB),
            )
        )
        print(f"  {idx:2d}. {iid} ({seq}, {bits:2d}-bit) | AI={roles[pick_idx]:7s} (slot {slots[pick_idx]}) | truth={slots[p_idx]}->Opt {truth_side}")

    look_set, check_set = set(look_ids), set(check_ids)
    _write_and_verify(REPO / "shared/explorer/web/puzzles/index.html", "live", live_puzzles, LIVE_W, LIVE_H, look_set, check_set, holdout_ids)
    _write_and_verify(HERE / "site/index.html", "offline", offline_puzzles, OFFLINE_W, OFFLINE_H, look_set, check_set, holdout_ids)


if __name__ == "__main__":
    main()
