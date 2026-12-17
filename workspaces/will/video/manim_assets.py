# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "tifffile", "imagecodecs", "pillow", "fonttools", "brotli", "qrcode", "cairosvg"]
# ///
"""Pictures for the Manim method scene (method_scene.py), from real data: dev image img_0147 with its 3 model masks (IMG), judged by judge v7,
and dev image img_0023 for the one-piece rule. Writes data/_work/video/manim_assets/*.png and judged.json.

usage: uv run manim_assets.py
"""
import json, os, sys
import numpy as np, tifffile, scipy.ndimage as ndi
from PIL import Image
from clips import lamella, overlay, SHOW, CLASSES, ERROR as RED, DOUBT, ROWS, FIB, REPO, OUT

IMG = "img_0147"  # same milling run as img_0146 of part 1; here image fit alone puts the truly best mask first, and no mask marks a material no agreed region shows (on img_0146 a few stray crack pixels decide it)
A = f"{OUT}/../manim_assets"; os.makedirs(A, exist_ok=True)
save = lambda arr, name: Image.fromarray(np.asarray(arr).astype(np.uint8)).save(f"{A}/{name}.png")

# the lab's view: one image, three model masks
g, ms, pr = lamella(IMG); models = [k for k in "ABCD" if k != pr]
save(g, "image")
for n, k in enumerate(models):
    save(overlay(g, ms[k], SHOW, 0.45), f"mask{n}")

# question 1: where the masks differ, on the image
differ = ~np.all([ms[k] == ms[models[0]] for k in models], 0)
f = np.repeat(g[..., None], 3, -1).astype(np.float32); ring = ndi.binary_dilation(differ, iterations=4)
f[ring] = f[ring] * 0.2 + np.array(RED) * 0.8
save(f, "differ")

# question 3: the vote, how many of the three say lamella at each pixel
votes = sum((ms[k] == 2).astype(np.float32) for k in models) / 3
f = np.repeat(g[..., None], 3, -1).astype(np.float32); col = np.array(CLASSES[2], np.float32)
f = f * (1 - 0.6 * votes[..., None]) + col * 0.6 * votes[..., None]
f[(votes > 0) & (votes < 1)] = f[(votes > 0) & (votes < 1)] * 0.3 + np.array(RED) * 0.7
save(f, "vote")

# question 2: one piece against pieces (img_0023: corrected mask, and model D with loose bits)
g2, ms2, pr2 = lamella("img_0023")
lab, n = ndi.label(ms2["D"] == 2); s = np.bincount(lab.ravel()); s[0] = 0; loose = (lab > 0) & (lab != int(np.argmax(s)))
save(overlay(g2, ms2[pr2], {2: CLASSES[2]}, 0.5), "onepiece")
f = overlay(g2, ms2["D"], {2: CLASSES[2]}, 0.5).astype(np.float32); f[loose] = RED
f[ndi.binary_dilation(loose, iterations=8) & ~ndi.binary_dilation(loose, iterations=4)] = RED
save(f, "pieces")

# what judge v7 says about the three model masks
sys.path.insert(0, f"{REPO}/shared/app")
from mask_inbox.judge.v7 import judge
im = tifffile.imread(f"{FIB}/{ROWS[IMG]['image']}")
out = judge(im, [ms[k] for k in models], "lamella")
scores = [m["rank_score"] for m in out["masks"]]; order = [int(i) for i in np.argsort(scores)[::-1]]
wrong = [float((ms[k] != ms[pr]).mean()) for k in models]
top = order[0]; mp = np.asarray(out["masks"][top]["map"], np.float32)
base = overlay(g, ms[models[top]], SHOW, 0.30).astype(np.float32)
lvl = np.clip((mp - 0.5) / 0.5, 0, 1); dc = np.array(DOUBT, np.float32); on = mp > 0.5
mcol = np.where((lvl < .5)[..., None], dc[0] + (dc[1] - dc[0]) * (lvl * 2)[..., None], dc[1] + (dc[2] - dc[1]) * ((lvl - .5) * 2)[..., None])
base[on] = base[on] * 0.15 + mcol[on] * 0.85
save(base, "errormap")
json.dump({"order": order, "verdict": out["verdict"]["balanced"], "why": out["why"], "wrong_share": wrong, "models": models},
          open(f"{A}/judged.json", "w"), indent=1)
print(json.load(open(f"{A}/judged.json")))


# ---------------------------------------------------------------- inside the judge (for method_scene.py: Inside), the same maths as judge v7, step by step
from mask_inbox.judge.v7 import checks as v7c, lamella as v7l, volumes as v7v, smaller
from mask_inbox.judge.v5 import N, MODES, ONE_PIECE

ims = [ms[k] for k in models]
img, sm = smaller(im.astype(np.float32), ims, v7l.DOWN)
q25, q50, q75 = np.percentile(img, [25, 50, 75]); img = np.clip((img - q50) / (q75 - q25 + 1e-9), -4, 4).astype(np.float32)
fits, likely, differ, cracks = v7c.image_fit(img, sm, 0)
agree = [float(np.mean([(m == o).mean() for j, o in enumerate(sm) if j != i])) for i, m in enumerate(sm)]
border = [int((m[1:] != m[:-1]).sum() + (m[:, 1:] != m[:, :-1]).sum()) for m in sm]
share = [v7c.loose(m, 2) for m in ims]

# where all three agree (coloured by material) and where they differ (red), at the judge's size
g_small = np.asarray(Image.fromarray(g).resize(sm[0].shape[::-1], Image.LANCZOS))
f = np.repeat(g_small[..., None], 3, -1).astype(np.float32); same = ~differ
for c in (1, 2, 3):  # vacuum stays uncoloured, as in SHOW (yellow on black turns olive)
    w = same & (sm[0] == c); f[w] = f[w] * 0.45 + np.array(CLASSES[c]) * 0.55
ring = ndi.binary_dilation(differ, iterations=2); f[ring] = np.array(RED)
save(f, "agree_differ")

# the three numbers per pixel that the judge reads: brightness nearby (3 px), brightness further out (8 px) and texture (log local spread)
m3 = ndi.gaussian_filter(img, 3.0); sd = np.sqrt(np.maximum(ndi.gaussian_filter(img * img, 3.0) - m3 * m3, 0.0))
F = np.stack([m3, ndi.gaussian_filter(img, 8.0), np.log(sd + 1e-3)], -1).reshape(-1, 3).astype(np.float64); F = (F - F.mean(0)) / (F.std(0) + 1e-6)
rng = np.random.default_rng(0); L0 = sm[0].ravel(); agreeflat = same.ravel(); clouds = {}
for c in (1, 2, 3, 4, 0):
    p = np.flatnonzero(agreeflat & (L0 == c))
    if len(p) < 20: continue
    X = F[p][:, [0, 2]]; take = rng.choice(len(p), min(160, len(p)), replace=False)
    clouds[c] = {"n": int(len(p)), "pts": X[take].round(3).tolist(), "mean": X.mean(0).round(4).tolist(), "cov": np.cov(X.T).round(5).tolist()}
dp = np.flatnonzero(differ.ravel()); take = rng.choice(len(dp), min(140, len(dp)), replace=False)
disputed = {"pts": F[dp[take]][:, [0, 2]].round(3).tolist(), "labels": [[int(m.ravel()[dp[t]]) for m in sm] for t in take]}

# the error map of the first mask, in its three parts (checks.shared, EM-4)
top = order[0]; others = [j for j in range(3) if j != top]; trust = np.array([.5 + .5 * a for a in agree], np.float32)
apart_ = sum(trust[j] * (sm[j] != sm[top]).astype(np.float32) for j in others) / float(trust[others].sum())
ll = np.full((len(F), 5), -30.0); Lall = np.stack([m.ravel() for m in sm], 1)
for k in range(5):
    p = np.flatnonzero(agreeflat & (L0 == k))
    if len(p) >= 20: ll[:, k] = v7c._near(F, v7c._cloud(F[p[::max(1, len(p) // 15000)][:15000]]))
lik = np.exp(np.clip(ll - np.logaddexp.reduce(ll, axis=1, keepdims=True), -30, 0))
odd = ndi.gaussian_filter((1 - lik[np.arange(len(F)), np.clip(sm[top].ravel(), 0, 4)]).reshape(sm[top].shape).astype(np.float32), 1.0)
bad = v7c.impossible(sm[top]); full = v7c.shared(img, sm, agree)[top]


def heat(mp, name, base_mask=None):
    b = np.repeat(g_small[..., None], 3, -1).astype(np.float32) * 0.85 + 255 * 0.15
    lvl = np.clip((mp - .05) / .6, 0, 1)[..., None]; dc = np.array(DOUBT[1], np.float32)
    b = b * (1 - 0.9 * lvl) + dc * 0.9 * lvl; save(b, name)


heat(apart_, "em_apart"); heat(np.where(odd >= .85, 1.0, odd * .25), "em_odd")  # in the map: .15 of it where it is 0.85 or more, else .0375
print("odd>=.85 share", float((odd >= .85).mean()))
fb = np.zeros(bad.shape, np.float32); fb[ndi.binary_dilation(bad, iterations=3)] = 1; heat(fb, "em_impossible"); heat(full, "em_full")
truly = (ms[models[top]] != ms[pr])[::v7l.DOWN, ::v7l.DOWN][:full.shape[0], :full.shape[1]]
tw = np.repeat(g_small[..., None], 3, -1).astype(np.float32) * 0.85 + 255 * 0.15; tw[ndi.binary_dilation(truly, iterations=1)] = np.array(INK_ := (20, 20, 20)); save(tw, "em_truth")
hot = full >= np.percentile(full, 90)

# the fit, split: what the image says about each mask's disputed pixels, the length of its borders, and pixels of a material no agreed region shows (a stray crack)
lp = np.log(np.clip(likely, 1e-300, 1)) if likely is not None else None; Ld = Lall[differ.ravel()]
known = [c for c in range(5) if (agreeflat & (L0 == c)).sum() >= 20]
fit_parts = []
for a in range(3):
    lab = Ld[:, a]; ok = np.isin(lab, known)
    fit_parts.append({"image": float(lp[np.arange(len(lab))[ok], lab[ok]].sum()), "border": border[a], "unseen": int((~ok).sum())})
L = N["lamella"]
inside = {"fit_parts": fit_parts, "fits": [float(x) for x in fits], "border": border, "agree": agree, "loose": [float(s) for s in share], "one_piece": ONE_PIECE,
          "quality": float(np.interp(agree[top], L["iso_x"], L["iso_y"])), "iso_x": L["iso_x"], "iso_y": L["iso_y"], "accept_from": L["accept_from"],
          "reject_below": L["reject_below"], "verdicts": out["verdict"], "clouds": clouds, "disputed": disputed, "n_differ": int(differ.sum()), "n_pixels": int(differ.size),
          "wrong_found_top10": float(truly[hot].sum() / max(truly.sum(), 1)), "impossible_px": int(bad.sum())}
json.dump(inside, open(f"{A}/inside.json", "w"))
print({k: v for k, v in inside.items() if k not in ("clouds", "disputed", "iso_x", "iso_y")})

# vesicles: one tomogram, its 8 given masks, each against a vote of the other seven that learns how often each mask is right (STAPLE)
VB = f"{REPO}/data/cryoet/CryoET_Synaptic_Vesicle"; case = "CryoET020"
vim = tifffile.imread(f"{VB}/image/{case}.tiff").astype(np.float32); gt = tifffile.imread(f"{VB}/sample_groundtruth/{case}_gt.tiff") > 0
import glob
vfiles = sorted(glob.glob(f"{VB}/segmentations/{case}_pred_*.tif")); vms = [(tifffile.imread(p) > 0).astype(np.uint8) for p in vfiles]
scores, middle, _ = v7v.vote(vms)
dtrue = [float(2 * (m.astype(bool) & gt).sum() / (m.sum() + gt.sum())) for m in vms]
json.dump({"case": case, "files": [os.path.basename(p)[len(case) + 6:-4] for p in vfiles], "scores": scores, "middle": middle, "dice_true": dtrue}, open(f"{A}/vesicles.json", "w"))
print("vesicles", [round(s, 3) for s in scores], [round(d, 3) for d in dtrue])
del vim, vms

# placenta: one volume, its 10 given masks, each against a vote of the others in which masks that fit the image count for more (pictures: cand3d.py, in 3D)
PB = f"{REPO}/data/placenta/Hackathon"; case = "WL011"
pim = tifffile.imread(f"{PB}/image/{case}.tif").astype(np.float32); pgt = tifffile.imread(f"{PB}/sample_groundtruth/{case}_gt.tif") > 0
pfiles = sorted(glob.glob(f"{PB}/segmentations/{case}_pred_*.tif")); pms = [(tifffile.imread(p) > 0).astype(np.uint8) for p in pfiles]
from mask_inbox.judge.v7 import between, CFG
pi, psm = smaller(pim, pms, CFG["placenta"]["down"]); found, _ = v7v.by_image(between(pi), psm, CFG["placenta"]["spacing"])
fitv = [float(f["fit"][0]) for f in found]; w = np.clip(fitv, 1e-3, None) ** 4
jr = judge(pim, pms, "placenta"); rank = [float(m["rank_score"]) for m in jr["masks"]]  # the whole judge: exact copies count once
same = [[j for j in range(len(pms)) if j != i and np.array_equal(pms[i], pms[j])] for i in range(len(pms))]
pd = [float(2 * (m.astype(bool) & pgt).sum() / (m.sum() + pgt.sum())) for m in pms]
json.dump({"case": case, "files": [os.path.basename(p)[len(case) + 6:-4] for p in pfiles], "fit": fitv, "weight": (w / w.max()).tolist(), "rank": rank, "copies": same, "dice_true": pd}, open(f"{A}/placenta.json", "w"))
print("placenta fit", [round(x, 3) for x in fitv], "rank", [round(x, 3) for x in rank], same, "true", [round(x, 3) for x in pd])
