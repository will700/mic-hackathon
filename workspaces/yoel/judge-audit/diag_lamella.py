# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "tifffile", "imagecodecs"]
# ///
"""Deep forensic diagnostic on the 132 lamella dev images:
- Inspect 8-bit vs 16-bit image statistics (dtype, min, max, percentiles, skewness, dark bars, clipping).
- Inspect what distinguishes the proofread mask from the 3 model masks (area diff, boundary diff, connected components per class, topological violations, crack pixels, border smoothness, edge alignment).
- Inspect WHY energy_l1 fails on the ~45 missed dev images (especially 16-bit!).
"""
import csv, json, pathlib, sys
import numpy as np
import scipy.ndimage as ndi
import tifffile

REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "shared/app"))
from mask_inbox.judge import checks, prepare, CFG

split = json.loads((REPO / "shared/splits/lamella_split.json").read_text())
dev_ids = sorted(split["dev"])
cluster_of = {iid: c["cluster_id"] for c in split["clusters"] for iid in c["ids"]}
bits_of = {iid: c["bits"] for c in split["clusters"] for iid in c["ids"]}
data_rows = {r["image_id"]: r for r in csv.DictReader(open(REPO / "data/fibsem/data.csv"))}
key_rows = {r["image_id"]: r for r in csv.DictReader(open(REPO / "data/fibsem/key.csv"))}

root = REPO / "data/fibsem"
cfg = CFG["lamella"]

print("=== 16-BIT vs 8-BIT IMAGE STATS & FAILURE ANATOMY ===")
stats_by_bits = {8: [], 16: []}
topo_stats = {"proofread": [], "model": []}

for iid in dev_ids:
    row, krow = data_rows[iid], key_rows[iid]
    raw = tifffile.imread(root / row["image"])
    if raw.ndim == 3:
        raw = raw[..., 0]
    bits = bits_of[iid]
    p0, p1, p5, p50, p95, p99, p100 = np.percentile(raw, [0, 1, 5, 50, 95, 99, 100])
    zero_frac = float((raw == 0).mean())
    sat_frac = float((raw == raw.max()).mean())

    slots = ["A", "B", "C", "D"]
    ms_raw = [tifffile.imread(root / row[f"label_{s}"]) for s in slots]
    roles = [krow[s] for s in slots]
    p_idx = roles.index("proofread")

    img, ms = prepare(raw, ms_raw, cfg, True)
    e = checks.energy(img, ms)
    shares = [checks.loose(m, 2) for m in ms_raw]
    split_br = [s > 0.001 for s in shares]
    # Apply shipped rule
    eff = [e[i] - (1e12 if (split_br[i] and not all(split_br)) else 0) for i in range(4)]
    pred = int(np.argmax(eff))
    hit = int(pred == p_idx)

    # Check disputed pixel breakdown
    L = np.stack([m.ravel() for m in ms_raw], 1)
    agree = (L == L[:, :1]).all(1)
    disp_frac = float((~agree).mean())

    # Check class-pair transitions where proofread != best model
    truth = ms_raw[p_idx]
    best_m_idx = max([i for i in range(4) if i != p_idx], key=lambda i: (ms_raw[i] == truth).mean())
    diff_best = (ms_raw[best_m_idx] != truth)
    diff_frac_best = float(diff_best.mean())

    stats_by_bits[bits].append(dict(
        iid=iid, cl=cluster_of[iid], shape=raw.shape, dtype=str(raw.dtype),
        p0=p0, p1=p1, p50=p50, p99=p99, p100=p100, zero_frac=zero_frac, sat_frac=sat_frac,
        hit=hit, disp_frac=disp_frac, diff_frac_best=diff_frac_best,
        pred_role=roles[pred], gap=float(e[pred] - e[p_idx]),
    ))

    # Topological / morphological properties per mask (at full res)
    for i, m in enumerate(ms_raw):
        kind = "proofread" if i == p_idx else "model"
        # Loose fraction for each class 1 (Pt), 2 (Lamella), 4 (Vacuum)
        l_pt = checks.loose(m, 1)
        l_lam = checks.loose(m, 2)
        l_vac = checks.loose(m, 4)
        # Number of connected components (8-conn)
        st8 = np.ones((3, 3), int)
        n_pt = ndi.label(m == 1, st8)[1]
        n_lam = ndi.label(m == 2, st8)[1]
        n_crk = ndi.label(m == 3, st8)[1]
        n_vac = ndi.label(m == 4, st8)[1]
        # Holes inside lamella (filled lamella minus lamella, excluding cracks)
        lam_fill = ndi.binary_fill_holes(m == 2)
        holes_noncrack = int((lam_fill & (m != 2) & (m != 3)).sum())
        # Cracks not adjacent to lamella
        if (m == 3).any():
            lam_dil = ndi.binary_dilation(m == 2, st8, iterations=2)
            crk_outside = float(((m == 3) & ~lam_dil).sum() / (m == 3).sum())
        else:
            crk_outside = 0.0
        # Pt not adjacent to lamella
        if (m == 1).any():
            lam_dil3 = ndi.binary_dilation(m == 2, st8, iterations=3)
            pt_far = float(((m == 1) & ~lam_dil3).sum() / (m == 1).sum())
        else:
            pt_far = 0.0
        # Boundary length (proper non-wrapping 4-neighbor)
        bd = int((m[1:, :] != m[:-1, :]).sum() + (m[:, 1:] != m[:, :-1]).sum())
        topo_stats[kind].append(dict(
            iid=iid, l_pt=l_pt, l_lam=l_lam, l_vac=l_vac,
            n_pt=n_pt, n_lam=n_lam, n_crk=n_crk, n_vac=n_vac,
            holes_noncrack=holes_noncrack, crk_outside=crk_outside, pt_far=pt_far, bd=bd,
            has_crack=int((m == 3).any()), crack_px=int((m == 3).sum()),
        ))

for b in (8, 16):
    arr = stats_by_bits[b]
    print(f"\n--- {b}-bit (n={len(arr)}, hit={sum(x['hit'] for x in arr)}/{len(arr)} = {100*np.mean([x['hit'] for x in arr]):.1f}%) ---")
    print(f"  dtypes: {set(x['dtype'] for x in arr)}, shapes: {set(x['shape'] for x in arr)}")
    print(f"  median p1={np.median([x['p1'] for x in arr]):.1f}, p50={np.median([x['p50'] for x in arr]):.1f}, p99={np.median([x['p99'] for x in arr]):.1f}, p100={np.median([x['p100'] for x in arr]):.1f}")
    print(f"  median zero_frac={np.median([x['zero_frac'] for x in arr]):.4f}, sat_frac={np.median([x['sat_frac'] for x in arr]):.4f}")
    print(f"  median disp_frac={100*np.median([x['disp_frac'] for x in arr]):.3f}%, diff_best={100*np.median([x['diff_frac_best'] for x in arr]):.3f}%")
    if b == 16:
        for x in arr:
            print(f"    {x['iid']} ({x['cl']}): hit={x['hit']} pred={x['pred_role']:9s} p1={x['p1']:6.0f} p50={x['p50']:6.0f} p99={x['p99']:6.0f} disp={100*x['disp_frac']:.2f}% gap={x['gap']:.1f}")

print("\n=== TOPOLOGICAL COMPARISON: PROOFREAD (132) vs MODEL (396) ===")
for k in ("l_lam", "l_pt", "l_vac", "n_lam", "n_pt", "n_vac", "n_crk", "holes_noncrack", "crk_outside", "pt_far", "has_crack"):
    pv = np.array([x[k] for x in topo_stats["proofread"]])
    mv = np.array([x[k] for x in topo_stats["model"]])
    if k.startswith("l_") or k in ("crk_outside", "pt_far"):
        print(f"  {k:15s}: proof >0.001: {100*(pv>0.001).mean():5.1f}% (mean={pv.mean():.5f}) | model >0.001: {100*(mv>0.001).mean():5.1f}% (mean={mv.mean():.5f})")
    elif k == "holes_noncrack":
        print(f"  {k:15s}: proof >0: {100*(pv>0).mean():5.1f}% (>10px: {100*(pv>10).mean():5.1f}%) | model >0: {100*(mv>0).mean():5.1f}% (>10px: {100*(mv>10).mean():5.1f}%)")
    else:
        print(f"  {k:15s}: proof mean={pv.mean():.2f} med={np.median(pv):.1f} (>1: {100*(pv>1).mean():4.1f}%) | model mean={mv.mean():.2f} med={np.median(mv):.1f} (>1: {100*(mv>1).mean():4.1f}%)")

# Compare boundary length rank of proofread among the 4 masks!
bd_ranks = []
for i in range(len(dev_ids)):
    p_bd = topo_stats["proofread"][i]["bd"]
    m_bds = [topo_stats["model"][3*i + j]["bd"] for j in range(3)]
    all_bds = [p_bd] + m_bds
    bd_ranks.append(sorted(all_bds).index(p_bd))  # 0 = shortest border!
print(f"\n  Border length rank of proofread (0=shortest, 3=longest): counts={[bd_ranks.count(r) for r in range(4)]} (shortest={100*np.mean([r==0 for r in bd_ranks]):.1f}%)")
