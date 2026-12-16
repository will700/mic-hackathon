# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "tifffile", "imagecodecs", "pillow", "matplotlib"]
# ///
"""Pictures for the explorer's Explain tab, written to shared/explorer/web/results/xp_*.webp. Every picture is real data.
Lamella: dev images only; the key is read only to say which mask is which and to colour wrong pixels.
The numbers it prints go into the captions in shared/explorer/web/explain.json by hand: rerun, then check the captions.
Run from the repo root:  uv run workspaces/will/explain-figs/make_explain_figs.py            (40 s)
                         uv run --with torch workspaces/will/explain-figs/make_explain_figs.py reference   (GPU or CPU, 20 s)"""
import csv, json, sys
from pathlib import Path
import numpy as np, tifffile
from PIL import Image
from scipy import ndimage as ndi

R = Path.cwd(); sys.path.insert(0, str(R / "workspaces/will/results-figs"))
from make_figs import LAM, TRUTH, grey, norm, outline, tint  # noqa: E402
OUT = R / "shared/explorer/web/results"
D = R / "data/fibsem"
ROWS = {r["image_id"]: r for r in csv.DictReader(open(D / "data.csv"))}
KEY = {r["image_id"]: r for r in csv.DictReader(open(D / "key.csv"))}
SPLIT = json.load(open(R / "shared/splits/lamella_split.json")); DEV = SPLIT["dev"]
MODELS = ["model_1", "model_2", "model_3"]; RED, MAG, YEL, GRN = (229, 56, 59), (214, 51, 132), (255, 212, 0), (18, 161, 80)


def save(name, rgb, width=None):
    im = Image.fromarray(rgb)
    if width and width != im.width: im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS if width < im.width else Image.NEAREST)
    im.save(OUT / f"xp_{name}.webp", quality=80); print(f"  xp_{name}", im.size, (OUT / f"xp_{name}.webp").stat().st_size // 1024, "kB")


def lam(i):
    """Full-resolution image (0..1) and {who: label} for one lamella image."""
    r = ROWS[i]; a = tifffile.imread(D / r["image"]); a = norm((a[..., 0] if a.ndim == 3 else a).astype(np.float32))
    return a, {KEY[i][s]: tifffile.imread(D / r["label_" + s]) for s in "ABCD"}


def paint(base, lab, alpha=.45):
    o = base
    for k, c in LAM.items(): o = tint(o, lab == k, c, alpha)
    return o


H2 = (slice(None, None, 2), slice(None, None, 2))   # half size for display


def basics(i="img_0031"):
    a, L = lam(i); base = grey(a)[H2]
    save("lam_image", base); save("lam_mask", paint(base, L["proofread"][H2], .5))


def agreement(i="img_0155"):
    a, L = lam(i); base = grey(a)[H2]; print("agreement example", i)
    for m in MODELS:
        o = [L[x] for x in MODELS if x != m]
        alone = (L[m] != o[0]) & (L[m] != o[1])
        ag = np.mean([(L[m] == x).mean() for x in o]); acc = (L[m] == L["proofread"]).mean()
        pic = tint(paint(base, L[m][H2], .3), ndi.binary_dilation(alone, iterations=1)[H2], MAG, .9)
        save(f"agree_{m[-1]}", pic, 512); print(f"   {m}: agrees with the other two on {100 * ag:.2f}% of pixels, stands alone on {100 * alone.mean():.2f}%, truly right on {100 * acc:.2f}%")


def image_fit(i="img_0031"):
    """The three steps of image fit on the Results tab's example image: where the 4 masks agree, what each material looks like there, and the disputed strip."""
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    a, L = lam(i); S = np.stack([L[KEY[i][s]] for s in "ABCD"]); agree = (S == S[:1]).all(0); dis = ~agree
    base = grey(a)[H2]
    save("fit_agreed", tint(paint(base, np.where(agree, S[0], 0)[H2], .55), ndi.binary_dilation(dis, iterations=1)[H2], (255, 255, 255), 1))
    who = [KEY[i][s] for s in "ABCD"]; p = who.index("proofread")
    ag = [np.mean([(l == o).mean() for j, o in enumerate(S) if j != q]) for q, l in enumerate(S)]; g = int(np.argmax(ag))
    lab, n = ndi.label(S[g] != S[p]); sz = np.bincount(lab.ravel()); sz[0] = 0; blob = lab == sz.argmax()
    ka, kp = int(np.bincount(S[g][blob]).argmax()), int(np.bincount(S[p][blob]).argmax())
    m = ndi.gaussian_filter(a, 3); names = {0: "background", 1: "platinum", 2: "lamella", 3: "cracks", 4: "vacuum"}
    cols = {0: "#8a9096", 1: "#f5a623", 2: "#2e9e4f", 3: "#e5383b", 4: "#c9b000"}
    fig, ax = plt.subplots(figsize=(6.4, 3.3), dpi=150); bins = np.linspace(0, 1, 70)
    for k in sorted({ka, kp}):
        ax.hist(m[agree & (S[0] == k)], bins=bins, density=True, color=cols[k], alpha=.55, label=f"{names[k]}, where all 4 masks agree")
    ax.hist(m[blob], bins=bins, density=True, histtype="step", color="#16181a", lw=2.2, label="the disputed strip")
    ax.set_xlabel("brightness (smoothed)"); ax.set_yticks([]); ax.legend(frameon=False, fontsize=9, loc="upper left", bbox_to_anchor=(0.0, 1.0)); ax.set_xlim(0.1, 1.0)
    for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
    fig.tight_layout(); fig.savefig(OUT / "xp_fit_hist.png", facecolor="white"); plt.close(fig)
    Image.open(OUT / "xp_fit_hist.png").convert("RGB").save(OUT / "xp_fit_hist.webp", quality=88); (OUT / "xp_fit_hist.png").unlink()
    print("image fit example", i, f"strip {int(blob.sum())} px: agreement's pick ({who[g]}) says {names[ka]}, the corrected mask says {names[kp]};",
          f"strip brightness {m[blob].mean():.2f}, {names[ka]} {m[agree & (S[0] == ka)].mean():.2f}, {names[kp]} {m[agree & (S[0] == kp)].mean():.2f}")
    # the harsh yardstick on the same image: every pixel where the best model differs from the corrected mask, at true size
    best = max(MODELS, key=lambda x: (L[x] == L["proofread"]).mean()); diff = L[best] != L["proofread"]
    d2 = diff.reshape(diff.shape[0] // 2, 2, diff.shape[1] // 2, 2).any((1, 3))
    save("yard", tint(base, d2, RED, 1)); print(f"   yardstick: {best} differs from the corrected mask on {100 * diff.mean():.2f}% of pixels")


def tiny_pieces(lab):
    """Pieces under 1% of the biggest piece of the same class, as in the judge's shape_frag."""
    small = np.zeros(lab.shape, bool); n_small = 0
    for c in range(1, 5):
        cc, n = ndi.label(lab == c)
        if n <= 1: continue
        sz = np.bincount(cc.ravel())[1:]; tiny = sz < max(sz.max() * 0.01, 1)
        n_small += int(tiny.sum()); small |= np.isin(cc, np.flatnonzero(tiny) + 1)
    return n_small, small


def loose_pieces():
    best = None
    for i in DEV:
        r = ROWS[i]
        for s in "ABCD":
            if KEY[i][s] == "proofread": continue
            n, small = tiny_pieces(tifffile.imread(D / r["label_" + s]))
            if best is None or n > best[0]: best = (n, i, KEY[i][s])
    n, i, m = best; a, L = lam(i); base = grey(a); _, small = tiny_pieces(L[m]); np_, _ = tiny_pieces(L["proofread"])
    print("loose pieces example", i, m, f"{n} loose pieces; the corrected mask of the same image has {np_}; truly right on {100 * (L[m] == L['proofread']).mean():.2f}% of pixels")
    ring = ndi.binary_dilation(small, iterations=9) & ~ndi.binary_dilation(small, iterations=5)
    save("frag_full", tint(paint(base, L[m], .4), ring, RED, 1)[H2])
    dens = ndi.uniform_filter(small.astype(np.float32), 300); cy, cx = np.unravel_index(dens.argmax(), dens.shape)
    y0 = int(np.clip(cy - 150, 0, a.shape[0] - 300)); x0 = int(np.clip(cx - 225, 0, a.shape[1] - 450)); sl = (slice(y0, y0 + 300), slice(x0, x0 + 450))
    ring2 = ndi.binary_dilation(small, iterations=5) & ~ndi.binary_dilation(small, iterations=3)
    save("frag_zoom", tint(paint(base, L[m], .45), ring2, RED, 1)[sl], 768); save("frag_clean", paint(base, L["proofread"], .45)[sl], 768)


def error_map(i="img_0155", m="model_3"):
    a, L = lam(i); base = grey(a)[H2]; o = [L[x] for x in MODELS if x != m]
    wrong = L[m] != L["proofread"]; flag = (L[m] != o[0]) | (L[m] != o[1])
    save("map_mask", paint(base, L[m][H2], .45), 512)
    save("map_wrong", tint(base, ndi.binary_dilation(wrong, iterations=1)[H2], RED, .9), 512)
    save("map_flag", tint(base, ndi.binary_dilation(flag, iterations=1)[H2], YEL, .9), 512)
    print("error map example", i, m, f"wrong on {100 * wrong.mean():.1f}% of pixels; the map marks {100 * flag.mean():.1f}% of the image and holds {100 * (wrong & flag).sum() / wrong.sum():.0f}% of the wrong pixels")


def verdicts():
    """One accepted, one reviewed and one rejected given model mask, by judge version 5's lamella limits (balanced mode)."""
    P = json.load(open(R / "workspaces/will/overnight/judge/params_lamella.json")); rows = []
    for i in DEV:
        r = ROWS[i]; L = {KEY[i][s]: tifffile.imread(D / r["label_" + s]) for s in "ABCD"}
        for m in MODELS:
            ag = float(np.mean([(L[m] == L[x]).mean() for x in MODELS if x != m])); acc = float((L[m] == L["proofread"]).mean())
            rows.append((ag, acc, i, m))
    q = np.interp([r[0] for r in rows], P["iso_x"], P["iso_y"]); acc_from, rej = P["accept_from"]["balanced"], P["reject_below"]
    v = np.where(q >= acc_from, "accept", np.where(q < rej, "reject", "review")); bad = np.array([r[1] for r in rows]) < P["bad_below_accuracy"]
    for k in ("accept", "review", "reject"): print(f"   {k}: {int((v == k).sum())} of {len(rows)} masks, {int(bad[v == k].sum())} of them bad (limits fitted on these same masks)")
    pick = {"accept": sorted([r for r, x in zip(rows, v) if x == "accept"])[int((v == "accept").sum() * .5)],
            "review": sorted([r for r, x, b in zip(rows, v, bad) if x == "review" and b])[0],
            "reject": sorted([r for r, x in zip(rows, v) if x == "reject"])[0]}
    for k, (ag, acc, i, m) in pick.items():
        a, L = lam(i); base = grey(a)[H2]; wrong = ndi.binary_dilation(L[m] != L["proofread"], iterations=1)[H2]
        save(f"v_{k}", outline(paint(base, L[m][H2], .45), wrong, RED, 1), 512)
        print(f"   {k} example: {i} {m}, agrees with the other two on {100 * ag:.2f}%, truly right on {100 * acc:.2f}% (wrong pixels outlined in red)")


def sequence_and_bits():
    cl = [c for c in SPLIT["clusters"] if c["bits"] == 8 and c["size"] >= 4 and all(i in DEV for i in c["ids"])]
    c = sorted(cl, key=lambda c: c["size"])[len(cl) // 2]; print("sequence example", c["cluster_id"], c["size"], "frames:", c["ids"][:4])
    for k, i in enumerate(c["ids"][:4]): save(f"seq_{k + 1}", grey(lam(i)[0])[H2], 384)
    for bits in (8, 16):
        ids = [i for c in SPLIT["clusters"] if c["bits"] == bits for i in c["ids"] if i in DEV]; i = ids[len(ids) // 2]
        raw = tifffile.imread(D / ROWS[i]["image"]); save(f"bit{bits}", grey(lam(i)[0])[H2], 384); print(f"   {bits}-bit example {i}: dtype {raw.dtype}, values {raw.min()} to {raw.max()}")


def order(case="CryoET008", best="pred_293", worst="pred_106"):
    """The best and the worst of the 8 given masks of the tomogram the order demo uses, on the Results tab's slice and crop."""
    Dv = R / "data/cryoet/CryoET_Synaptic_Vesicle"
    img = tifffile.imread(Dv / "image" / f"{case}.tiff"); gt = tifffile.imread(Dv / "sample_groundtruth" / f"{case}_gt.tiff") > 0
    z = int(np.argmax(gt.sum((1, 2)))); ys, xs = np.nonzero(gt[z]); cy, cx = int(np.median(ys)), int(np.median(xs)); S = 150
    sl = (slice(max(cy - S // 2, 0), max(cy - S // 2, 0) + S), slice(max(cx - S // 2, 0), max(cx - S // 2, 0) + S))
    base = grey(ndi.gaussian_filter(img[z].astype(np.float32), 1))[sl]; T = gt[z][sl]
    for name, f in (("ord_best", best), ("ord_worst", worst)):
        vol = tifffile.imread(Dv / "segmentations" / f"{case}_{f}.tif") > 0; M = vol[z][sl]
        save(name, tint(tint(tint(base, M & T, GRN, .6), M & ~T, RED, .85), T & ~M, TRUTH, .85), 450)
        print(f"   {f}: Dice {2 * (vol & gt).sum() / (vol.sum() + gt.sum()):.3f} on the whole tomogram")


def reference(case="CryoET030"):
    """Same slice and crop as the Results tab's day_wrong / day_ref: the image, the given mask, and the reference model's own mask."""
    import glob
    sys.path.insert(0, str(R / "workspaces/will/dayrun/reference")); from reference_check import ref_agree
    Dv = R / "data/cryoet/CryoET_Synaptic_Vesicle"
    img = tifffile.imread(Dv / "image" / f"{case}.tiff").astype(np.float32); gt = tifffile.imread(Dv / "sample_groundtruth" / f"{case}_gt.tiff") > 0
    ms = [tifffile.imread(f) > 0 for f in sorted(glob.glob(f"{Dv}/segmentations/{case}_pred_*.tif"))]
    dice = [2 * (m & gt).sum() / (m.sum() + gt.sum()) for m in ms]; m = ms[int(np.argmin(dice))]
    r = ref_agree(img, m, {}, object="vesicle"); ref = m ^ (r["map"] > 0)
    z = int(np.argmax([(m[k] != gt[k]).sum() for k in range(len(m))])); err = (m[z] != gt[z]).astype(float)
    cy, cx = ndi.center_of_mass(ndi.uniform_filter(err, 64) == ndi.uniform_filter(err, 64).max())
    y0 = int(np.clip(cy - 128, 0, img.shape[1] - 256)); x0 = int(np.clip(cx - 128, 0, img.shape[2] - 256)); crop = lambda a: a[y0:y0 + 256, x0:x0 + 256]
    g = grey(crop(img[z]))
    save("ref_image", g, 512); save("ref_mask", tint(g, crop(m[z]), (232, 89, 12), .8), 512); save("ref_model", tint(g, crop(ref[z]), (112, 72, 232), .8), 512)
    print("reference example", case, "slice", z, "given mask true Dice", round(min(dice), 3), "overlap with the reference", round(r["value"], 3),
          "| the reference's own Dice with the answer", round(2 * (ref & gt).sum() / (ref.sum() + gt.sum()), 3))




def app_shots():
    """The app's own screenshots (shared/app/mask_inbox/docs/), made smaller for this tab. Their scores are placeholders."""
    for n in ("inbox", "question", "result"):
        save(f"app_{n}", np.asarray(Image.open(R / f"shared/app/mask_inbox/docs/{n}.webp").convert("RGB")), 1000)


if __name__ == "__main__":
    todo = sys.argv[1:] or ["basics", "agreement", "image_fit", "loose_pieces", "error_map", "verdicts", "sequence_and_bits", "order", "app_shots"]
    for t in todo: print(t); globals()[t]()
