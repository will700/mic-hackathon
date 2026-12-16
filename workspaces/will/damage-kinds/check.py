# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "tifffile", "imagecodecs", "pillow"]
# ///
"""Check damage_kinds on the given placenta masks.   usage: uv run check.py   -> report.md, wl014_kinds.png

1. WL014 (no label): do the kinds match what a person sees? (Will's look, 16 Dec: 063/068/134 shrunk, 086/197 bites, 007/139 specks, 160/049 clean.)
2. WL011 and WL019 (real labels, scored ONCE with the radius fixed beforehand): is the kind named from the other masks the kind the real label gives?
"""
import glob, os, re, sys, time
import numpy as np, tifffile
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "../../..")); R = f"{REPO}/data/placenta/Hackathon"
sys.path.insert(0, HERE)
from damage_kinds import KINDS, vote, shares, sentence

half = lambda a: np.ascontiguousarray(a[::2, ::2, ::2])   # as the judge's _prep_mask (down=2)
COL = np.array([[0, 0, 0], [230, 60, 60], [255, 150, 200], [160, 0, 200], [250, 220, 0], [255, 140, 0], [0, 230, 120]], np.uint8)


def load(c):
    f = sorted(glob.glob(f"{R}/segmentations/{c}_pred_*.tif"))
    return [re.search(r"_pred_(\d+)", x)[1] for x in f], [half(tifffile.imread(x) > 0) for x in f]


def rank(v): return np.argsort(np.argsort(v)).astype(float)
def spear(a, b): return float(np.corrcoef(rank(a), rank(b))[0, 1]) if np.std(a) > 0 and np.std(b) > 0 else float("nan")


out = ["# Damage kinds on the given placenta masks (`check.py`)", ""]
t0 = time.time(); ids, M = load("WL014"); img = half(tifffile.imread(f"{R}/image/WL014.tif")); z = 105   # slice 211 of 512
out += ["## WL014 (no label): kinds named from the vote of the other 9 masks, as % of the voted tissue", "", "| Candidate on the site | File | " + " | ".join(KINDS) + " | Sentence |", "|---|---|" + "---|" * (len(KINDS) + 1)]
g = img[z]; lo, hi = np.percentile(g, [1, 99]); g8 = (np.clip((g - lo) / (hi - lo), 0, 1) * 255).astype(np.uint8); tiles = []
for i, m in enumerate(M):
    oth = [o for j, o in enumerate(M) if j != i]; s, lab = shares(m, vote(oth))
    out.append(f"| {i + 1} | {ids[i]} | " + " | ".join(f"{100 * x:.1f}" for x in s) + f" | {sentence(s, 'the other 9')} |")
    rgb = np.stack([g8] * 3, -1).astype(float); rgb[m[z]] = rgb[m[z]] * 0.6 + np.array([0, 170, 255]) * 0.4
    k = lab[z] > 0; rgb[k] = rgb[k] * 0.25 + COL[lab[z]][k] * 0.75
    im = Image.fromarray(np.kron(rgb.astype(np.uint8), np.ones((2, 2, 1), np.uint8))); d = ImageDraw.Draw(im); d.rectangle([0, 0, 511, 15], fill=(0, 0, 0))
    d.text((3, 2), f"Candidate {i + 1} ({ids[i]}): {sentence(s, 'others')[16:]}", fill=(255, 255, 255)); tiles.append(np.array(im))
leg = Image.new("RGB", (512, 512), (20, 20, 20)); d = ImageDraw.Draw(leg)
for k, name in enumerate(["blue: the mask"] + KINDS):
    d.rectangle([20, 30 + 40 * k, 50, 55 + 40 * k], fill=(0, 170, 255) if k == 0 else tuple(int(x) for x in COL[k])); d.text((65, 36 + 40 * k), name, fill=(255, 255, 255))
tiles += [np.array(leg), np.kron(np.stack([g8] * 3, -1), np.ones((2, 2, 1), np.uint8))]
sheet = np.zeros((3 * 512, 4 * 512, 3), np.uint8)
for k, t in enumerate(tiles): sheet[(k // 4) * 512:(k // 4 + 1) * 512, (k % 4) * 512:(k % 4 + 1) * 512] = t
Image.fromarray(sheet).save(f"{HERE}/wl014_kinds.png", optimize=True); print("WL014", f"{time.time() - t0:.0f}s", flush=True)

out += ["", "## WL011 and WL019 (real labels): the kind named from the other masks against the kind the real label gives", ""]
allv, allt, match, match2 = [], [], [], []
for c in ("WL011", "WL019"):
    ids, M = load(c); gt = half(tifffile.imread(f"{R}/sample_groundtruth/{c}_gt.tif") > 0)
    out += [f"### {c}", "", "| File | True Dice | Main kind, real label | Main kind, other masks | Same |", "|---|---|---|---|---|"]
    for i, m in enumerate(M):
        oth = [o for j, o in enumerate(M) if j != i]; sv, _ = shares(m, vote(oth)); st, _ = shares(m, gt)
        dice = 2 * (m & gt).sum() / (m.sum() + gt.sum()); same = sv.argmax() == st.argmax()
        allv.append(sv); allt.append(st); match.append(same); match2.append(sv.argmax() in np.argsort(-st)[:2])
        out.append(f"| {ids[i]} | {dice:.3f} | {KINDS[st.argmax()]} ({100 * st.max():.0f}%) | {KINDS[sv.argmax()]} ({100 * sv.max():.0f}%) | {'yes' if same else 'no'} |")
    out.append(""); print(c, f"{time.time() - t0:.0f}s", flush=True)
V, T = np.array(allv), np.array(allt); tm = T.argmax(1)
out += [f"- **Main kind named right: {sum(match)} of {len(match)}** masks (in the real label's top two: {sum(match2)} of {len(match2)}).",
        "- True main kinds: " + ", ".join(f"{KINDS[k]} {int((tm == k).sum())}" for k in range(len(KINDS)) if (tm == k).any())
        + f"; always naming the commonest would be right for {np.bincount(tm).max()} of {len(tm)}.",
        "- Each kind's share from the other masks against its share from the real label (rank correlation over the 20 masks; mean true share): "
        + ", ".join(f"{KINDS[k]} {spear(V[:, k], T[:, k]):.2f} ({100 * T[:, k].mean():.1f}%)" for k in range(len(KINDS))) + ".", ""]
open(f"{HERE}/report.md", "w").write("\n".join(out)); print("\n".join(out))
