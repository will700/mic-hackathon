# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "scipy", "torch", "tifffile", "imagecodecs", "scikit-image", "scikit-learn", "onnxruntime"]
# ///
"""E22 (Will's P1): does the Accept of the judge the app ships (judge_with_reference_accept, unchanged) hold on masks with REAL model mistakes?
Masks: our own 11 trained models per 3D volume (data/_work/overnight/t1/masks; none trained on the volume it scores).
Configurations per volume (seeded by the volume name):
  one     each own mask alone                      (sealed + labelled volumes only: the shipped @loop reference trained on the loop volumes)
  two     5 random pairs of own masks              (sealed + labelled only, same reason)
  rand3   5 random draws of 3 own masks            (all volumes: 3+ masks use agreement, no reference)
  fam3    the three 2D seeds u2d_s0, u2d_s1, u2d_s2 (one family: shared mistakes)
  all11   all own masks
  g2o1    2 given + 1 own, 3 draws
Truth: Dice with the vote of the given masks (loop, sealed: E.truth_table) and with the real label (labelled volumes; reported apart, nothing chosen).
Placenta: own masks are at 2x down, so they are scaled up x2 to the full-size image the app would see.
usage (repo root): uv run workspaces/will/dayrun/e22/accept_real.py run vesicle|placenta [K/N]   -> data/_work/dayrun/e22/<case>.json
"""
import glob, json, os, sys, time
import numpy as np, tifffile

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "../../../.."))
sys.path.insert(0, os.path.join(HERE, "../reference")); sys.path.insert(0, os.path.join(HERE, "../e1"))
OUT = os.path.join(REPO, "data/_work/dayrun/e22"); W = os.path.join(REPO, "data/_work/overnight")
SRC = {"vesicle": ("data/cryoet/CryoET_Synaptic_Vesicle", ".tiff"), "placenta": ("data/placenta/Hackathon", ".tif")}
FAM = ["u2d_s0", "u2d_s1", "u2d_s2"]


def load(c, ds):
    from sam_checks import T1RECIPES
    d, ext = SRC[ds]; T1 = json.load(open(f"{W}/t1/split.json")); info = T1[c]
    img = tifffile.imread(f"{REPO}/{d}/image/{c}{ext}")
    given = {f"{c}/given_{f.split('_pred_')[1][:-4]}": tifffile.imread(f) > 0 for f in sorted(glob.glob(f"{REPO}/{d}/segmentations/{c}_pred_*.tif"))}
    z = np.load(f"{W}/t1/cache/{c}.npz"); sh = tuple(z["shape"]); h = 1 - info["half"] if info["part"] == "loop" else 0; own = {}
    for r in T1RECIPES:
        f = f"{W}/t1/masks/{c}__{r}__h{h}.npz"
        if not os.path.exists(f): continue
        m = np.unpackbits(np.load(f)["mask"], axis=-1)[..., : sh[-1]] > 0
        if m.shape != img.shape:
            m = m.repeat(2, 0).repeat(2, 1).repeat(2, 2)
            m = np.pad(m, [(0, a - b) for a, b in zip(img.shape, m.shape)], mode="edge")
        assert m.shape == img.shape, (c, r, m.shape, img.shape)
        own[f"{c}/{r}"] = m
    gt = None
    if info["part"] == "labelled": gt = tifffile.imread(f"{REPO}/{d}/sample_groundtruth/{c}_gt{ext}") > 0
    return img, given, own, info["part"], gt


def configs(c, given, own, part):
    rng = np.random.default_rng(abs(hash(c)) % 2**32 if False else int.from_bytes(c.encode(), "little") % 2**32)
    o = sorted(own); g = sorted(given); out = []
    if part != "loop":
        out += [("one", [k]) for k in o]
        out += [("two", list(rng.choice(o, 2, replace=False))) for _ in range(5)]
    out += [("rand3", list(rng.choice(o, 3, replace=False))) for _ in range(5)]
    fam = [f"{c}/{r}" for r in FAM if f"{c}/{r}" in own]
    if len(fam) == 3: out.append(("fam3", fam))
    out.append(("all11", o))
    out += [("g2o1", list(rng.choice(g, 2, replace=False)) + [str(rng.choice(o))]) for _ in range(3)]
    return out


def run_case(c, ds):
    f = f"{OUT}/{c}.json"
    if os.path.exists(f): return
    from judge_with_reference import judge_with_reference_accept as J
    img, given, own, part, gt = load(c, ds); allm = {**given, **own}; rows = []
    for name, ids in configs(c, given, own, part):
        t0 = time.time(); out = J(img, [allm[k] for k in ids], ds)
        sc = [r["rank_score"] for r in out["masks"]]; top = int(np.argmax(sc))
        rd = None
        if gt is not None:
            m = allm[ids[top]]; rd = float(2 * (m & gt).sum() / (m.sum() + gt.sum()))
        rows.append(dict(config=name, ids=ids, top=ids[top], verdict=out["verdict"], quality=[r["quality"] for r in out["masks"]], scores=sc,
                         why=out["why"], real_dice_top=rd, seconds=time.time() - t0))
        print(c, name, len(ids), out["verdict"]["balanced"], f"{time.time() - t0:.1f}s", flush=True)
    os.makedirs(OUT, exist_ok=True); json.dump(dict(case=c, dataset=ds, part=part, rows=rows), open(f, "w"))


if __name__ == "__main__":
    if sys.argv[1] == "run":
        from sam_checks import cases
        ds = sys.argv[2]; cs = cases(ds)
        if len(sys.argv) > 3:
            k, n = map(int, sys.argv[3].split("/")); cs = cs[k::n]
        for c in cs: run_case(c, ds)
    elif sys.argv[1] == "case":   # one volume, to measure memory and time
        run_case(sys.argv[2], sys.argv[3])
