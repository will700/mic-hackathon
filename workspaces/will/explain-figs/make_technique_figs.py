# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "tifffile", "imagecodecs", "pillow", "scikit-image"]
# ///
"""One real worked example for every technique, for the "Techniques in pictures" page of the explorer's Explain tab.

Every technique in workspaces/will/overnight/techniques.py (the judge's library) is run on the same lamella dev image
(img_0155): on a clearly bad model mask (model_3, which calls the top of the slab vacuum) and on a good mask
(one-mask techniques: the corrected mask; techniques that compare masks: the best of the three model masks).
For each it draws what the technique looks at and saves the technique's own sentence. Nothing is tuned or chosen here.
Writes shared/explorer/web/results/tk_ex_*.webp (the example) and results/techniques_examples.json (each technique's sentence and value).
The moving pictures come from make_technique_videos.py, which imports this file.
The two 3D-only techniques use the given masks of vesicle tomogram CryoET008. The key is read only to name the masks.
Run from the repo root: uv run workspaces/will/explain-figs/make_technique_figs.py      (about a minute)"""
import csv, json, sys
from pathlib import Path
import numpy as np, tifffile
from PIL import Image
from scipy import ndimage as ndi

R = Path.cwd(); sys.path.insert(0, str(R / "workspaces/will/results-figs")); sys.path.insert(0, str(R / "workspaces/will/overnight"))
from make_figs import LAM, grey, norm, tint  # noqa: E402
import techniques as T  # noqa: E402
OUT = R / "shared/explorer/web/results"; D = R / "data/fibsem"
ROWS = {r["image_id"]: r for r in csv.DictReader(open(D / "data.csv"))}
KEY = {r["image_id"]: r for r in csv.DictReader(open(D / "key.csv"))}
DEV = set(json.load(open(R / "shared/splits/lamella_split.json"))["dev"])
MODELS = ["model_1", "model_2", "model_3"]
RED, GRN, WHITE, BLUE, MAG, ORA = (229, 56, 59), (31, 138, 76), (255, 255, 255), (60, 120, 255), (214, 51, 132), (232, 89, 12)
CFG = dict(fg=[2], frag=[1, 2, 3, 4], layer=(1, 2), spacing=(1, 1))


def save(name, rgb, width=420):
    if not name.startswith("ex_") and "stills" not in sys.argv: return      # the page shows clips now (make_technique_videos.py); pass "stills" for the old pictures
    im = Image.fromarray(rgb); im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    im.save(OUT / f"tk_{name}.webp", quality=78)


def load(i):
    """Image and masks as the judge sees them: half size (image averaged, masks every second pixel)."""
    r = ROWS[i]; a = tifffile.imread(D / r["image"]); a = norm((a[..., 0] if a.ndim == 3 else a).astype(np.float32))
    a = a.reshape(a.shape[0] // 2, 2, a.shape[1] // 2, 2).mean((1, 3))
    return a, {KEY[i][s]: np.ascontiguousarray(tifffile.imread(D / r["label_" + s])[::2, ::2]) for s in "ABCD"}


def paint(base, lab, alpha=.45):
    o = base
    for k, c in LAM.items(): o = tint(o, lab == k, c, alpha)
    return o


def thick(b, n=1): return ndi.binary_dilation(b, iterations=n)


def flat(x, lab):
    """Paint-by-numbers: every region of the mask filled with its average value of x."""
    o = np.zeros_like(x)
    for c in np.unique(lab): o[lab == c] = x[lab == c].mean()
    return o


# ---- what each technique looks at, as a picture
def view(t, a, m, ctx, r, others=None):
    base = grey(a); b = T._border(m)
    if t == "fit_fisher": return grey(flat(ctx["g1"], m))
    if t == "fit_tex": return grey(flat(ctx["lstd"], m))
    if t == "fit_edge":
        g = ctx["grad"]; ref = np.percentile(g, 90) + 1e-9; e = grey(np.clip(g / ref, 0, 1) ** .7)
        return tint(tint(e, thick(b & (g / ref >= .5)), GRN, 1), thick(b & (g / ref < .5)), RED, 1)
    if t == "fit_self": return tint(paint(base, m, .35), r["map"] > .5, RED, .9)
    if t == "cond_dark": return tint(tint(tint(base, ctx["dark"], BLUE, .45), thick(b & ~ctx["dark"]), WHITE, 1), thick(b & ctx["dark"], 2), RED, 1)
    if t == "shape_frag":
        s = r["map"] > 0; return tint(paint(base, m, .4), thick(s, 7) & ~thick(s, 3), RED, 1)
    f = np.isin(m, CFG["fg"])
    if t == "shape_rough": return tint(tint(base, f, LAM[2], .35), thick(T._border(f), 2), ORA, 1)
    if t == "shape_area": return tint(base, f, LAM[2], .75)
    if t == "shape_thick":
        from skimage.morphology import skeletonize
        return tint(tint(base, f, LAM[2], .45), thick(skeletonize(f), 2), WHITE, 1)
    if t == "shape_layer":
        return tint(tint(tint(base, m == 2, LAM[2], .4), thick(m == 1, 2), LAM[1], 1), r["map"] > 0, RED, .8) if r["map"] is not None else paint(base, m)
    if t == "agree_median": return tint(paint(base, m, .3), thick(r["map"] > .75), MAG, .9)   # where it differs from every other mask
    if t in ("agree_vote", "agree_fitw"): return tint(paint(base, m, .3), thick(r["map"] > 0), MAG, .9)
    if t == "agree_size":
        v_, _ = T._vote(others, False); fv = np.isin(v_, CFG["fg"])
        return tint(tint(tint(base, f & fv, LAM[2], .4), f & ~fv, RED, .85), fv & ~f, BLUE, .85)
    if t == "agree_ds": return paint(base, m)
    raise KeyError(t)


def run(t, a, m, ctx, others=None, fits=None):
    if t in T.OTHERS: return T.FUN[t](a, m, ctx, others=others, classes=[0, 1, 2, 3, 4], binary=False, other_fits=fits, fg=CFG["fg"])
    return T.FUN[t](a, m, ctx, fg=CFG["frag"] if t == "shape_frag" else CFG["fg"], spacing=CFG["spacing"], layer=CFG["layer"])


def lamella(out, i="img_0155", who="model_3"):
    """One image for every technique: a clearly bad model mask, against the corrected mask (one-mask techniques)
    or the best of the three model masks (techniques that compare masks)."""
    a, Lb = load(i); ctx = T.features(a, CFG["spacing"]); P = Lb["proofread"]; base = grey(a)
    acc = lambda m: round(100 * float((m == P).mean()), 2)
    ms = {x: Lb[x] for x in MODELS}; best = max((x for x in MODELS if x != who), key=lambda x: (Lb[x] == P).mean())
    fit = {x: T.fit_self(a, ms[x], ctx)["value"] for x in MODELS}
    save("ex_image", base); save("ex_bad", paint(base, Lb[who])); save("ex_good", paint(base, P)); save("ex_wrong", tint(base, thick(Lb[who] != P), RED, .9))
    save("ex_texture", grey(ctx["lstd"])); save("ex_edges", grey(np.clip(ctx["grad"] / np.percentile(ctx["grad"], 99), 0, 1)))
    out["example"] = dict(image=i, bad=who, bad_right=acc(Lb[who]), best_model=best, best_right=acc(Lb[best]))
    for t in T.ONE + T.OTHERS:
        if t == "shape_zjump": continue
        if t in T.OTHERS:
            res = []
            for x in (who, best):
                oth = [ms[y] for y in MODELS if y != x]
                res.append((x, ms[x], run(t, a, ms[x], ctx, oth, [fit[y] for y in MODELS if y != x]), oth))
        else:
            res = [(who, Lb[who], run(t, a, Lb[who], ctx), None), ("proofread", P, run(t, a, P, ctx), None)]
        for tag, (x, m, r, oth) in zip(("bad", "good"), res):
            if t != "agree_ds": save(f"{t}_{tag}", view(t, a, m, ctx, r, oth))      # agree_ds has no picture: the page shows its table
        b, g = float(res[0][2]["value"]), float(res[1][2]["value"]); rel = abs(b - g) / max(abs(b), abs(g), 1e-9)
        same = res[0][2]["reason"] == res[1][2]["reason"]      # its own sentence comes out the same for both masks
        tag = "same" if same else ("differs" if rel > .15 else "same") if t in T.TWO_SIDED else "fooled" if b > g else "right"
        out[t] = dict(tag=tag, bad=dict(who=res[0][0], value=round(b, 3), says=res[0][2]["reason"], right=acc(res[0][1])),
                      good=dict(who=res[1][0], value=round(g, 3), says=res[1][2]["reason"], right=acc(res[1][1])))
        if t == "agree_ds": out[t]["table"] = dict(names=MODELS, rows=[[round(T.dice_multi(Lb[x], Lb[y], [0, 1, 2, 3, 4]), 2) for y in MODELS] for x in MODELS])
        print(f"{t:13s} {tag:8s} bad: {out[t]['bad']['says']}  |  good: {out[t]['good']['says']}")


def vesicles(out, case="CryoET008"):
    """The two techniques that only exist in 3D: jumps between slices, and mask drawn along the frame."""
    Dv = R / "data/cryoet/CryoET_Synaptic_Vesicle"
    img = tifffile.imread(Dv / "image" / f"{case}.tiff").astype(np.float32); gt = tifffile.imread(Dv / "sample_groundtruth" / f"{case}_gt.tiff") > 0
    fs = sorted((Dv / "segmentations").glob(f"{case}_pred_*.tif")); ms = [(tifffile.imread(f) > 0).astype(np.uint8) for f in fs]
    dice = [2 * ((m > 0) & gt).sum() / (m.sum() + gt.sum()) for m in ms]
    zj = [T.shape_zjump(img, m, {}, fg=[1]) for m in ms]; k = int(np.argmin([r["value"] for r in zj])); g = int(np.argmax([r["value"] for r in zj]))
    m = ms[k]; z = int(np.argmax((m[1:] != m[:-1]).sum((1, 2)))); S = 220
    ys, xs = np.nonzero(m[z] != m[z + 1]); cy, cx = int(np.median(ys)), int(np.median(xs))
    y0 = int(np.clip(cy - S // 2, 0, m.shape[1] - S)); x0 = int(np.clip(cx - S // 2, 0, m.shape[2] - S)); sl = (slice(y0, y0 + S), slice(x0, x0 + S))
    b0, b1 = grey(ndi.gaussian_filter(img[z], 1))[sl], grey(ndi.gaussian_filter(img[z + 1], 1))[sl]
    save("shape_zjump_mask", tint(b0, m[z][sl] > 0, ORA, .75)); save("shape_zjump_bad", tint(b1, m[z + 1][sl] > 0, ORA, .75))
    save("shape_zjump_good", tint(tint(b1, (m[z][sl] > 0) & (m[z + 1][sl] > 0), ORA, .35), m[z][sl] != m[z + 1][sl], RED, .9))
    out["shape_zjump"] = dict(image=case, slices=[z, z + 1], bad=dict(who=fs[k].stem.split("_", 1)[1], value=round(zj[k]["value"], 3), says=zj[k]["reason"], dice=round(float(dice[k]), 3)),
                              good=dict(who=fs[g].stem.split("_", 1)[1], value=round(zj[g]["value"], 3), says=zj[g]["reason"], dice=round(float(dice[g]), 3)))
    print("shape_zjump", out["shape_zjump"])
    fr = np.zeros(m.shape[1:], bool); fr[:10] = fr[-10:] = True; fr[:, :10] = fr[:, -10:] = True
    val = [float((x[:, fr] > 0).mean() / max((x > 0).mean(), 1e-9)) for x in ms]; k, g = int(np.argmax(val)), int(np.argmin(val)); z = int(np.argmax(ms[k][:, fr].sum(1)))
    base = grey(ndi.gaussian_filter(img[z], 1))
    for tag, j in (("mask", k), ("bad", k), ("good", g)):
        o = tint(base, ms[j][z] > 0, ORA, .8)
        if tag != "mask": o = tint(tint(o, fr, BLUE, .25), fr & (ms[j][z] > 0), RED, 1)
        save(f"shape_frame_{tag}", o)
    says = lambda v: f"the mask is {v:.1f}x as dense in the frame of each slice as overall"
    out["shape_frame"] = dict(image=case, bad=dict(who=fs[k].stem.split("_", 1)[1], value=round(-val[k], 3), says=says(val[k]), dice=round(float(dice[k]), 3)),
                              good=dict(who=fs[g].stem.split("_", 1)[1], value=round(-val[g], 3), says=says(val[g]), dice=round(float(dice[g]), 3)))
    print("shape_frame", out["shape_frame"])


if __name__ == "__main__":
    out = {}
    lamella(out); vesicles(out)
    (OUT / "techniques_examples.json").write_text(json.dumps(out, indent=1) + "\n")
