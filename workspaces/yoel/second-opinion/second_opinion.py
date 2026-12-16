# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "pandas", "torch", "tifffile", "imagecodecs"]
# ///
"""Score a lamella mask with NO other masks: how likely is it under a small network that learned from human-corrected masks of OTHER milling sequences?

Score = mean over pixels of log p(the mask's label | image), p clipped at 0.001. The same number works for 1 mask or 10: between masks of one image only the pixels where they differ matter.
Fixed before any result was seen: network, training length, the score, and the two tests below. 132 dev images, 5 folds by sequence, the holdout is never read.
  pick  which of the 4 given masks is the corrected one? Bar: energy_l1 (61% per image, 50% counting each sequence once)
  spot  one given model mask on its own: is it in the worst quarter? Bar: loose pieces 0.84, overnight one-mask judge 0.74, image-only control 0.73
Run from the repo root:  uv run workspaces/yoel/second-opinion/second_opinion.py train [--smoke]   then   ... score"""
import csv, json, sys, time
from pathlib import Path
import numpy as np, tifffile, torch, torch.nn as nn, torch.nn.functional as F
R = Path(__file__).resolve().parents[3]; D = R / "data/fibsem"; OUT = R / "data/_work/second_opinion"; SMOKE = "--smoke" in sys.argv
sp = json.load(open(R / "shared/splits/lamella_split.json")); DEV = sorted(sp["dev"]); FOLD = {i: int(f.split("_")[1]) for f, v in sp["dev_folds"].items() for i in v}
CL = {i: c["cluster_id"] for c in sp["clusters"] for i in c["ids"]}; BITS = {i: c["bits"] for c in sp["clusters"] for i in c["ids"]}
rows = {r["image_id"]: r for r in csv.DictReader(open(D / "data.csv"))}; key = {r["image_id"]: r for r in csv.DictReader(open(D / "key.csv"))}
dev = "mps" if torch.backends.mps.is_available() else "cuda" if torch.cuda.is_available() else "cpu"
ITERS, BS, CROP, BASE = (20 if SMOKE else 1000), 8, 256, 24

def image(i):  # half size, stretched to its own 1st and 99th percentile
    a = tifffile.imread(D / rows[i]["image"]); a = (a[..., 0] if a.ndim == 3 else a).astype(np.float32); a = a.reshape(512, 2, 768, 2).mean((1, 3))
    lo, hi = np.percentile(a, [1, 99]); return np.clip((a - lo) / (hi - lo + 1e-9), 0, 1).astype(np.float32)
def masks(i):
    L = {key[i][s]: tifffile.imread(D / rows[i]["label_" + s]) for s in "ABCD"}; return L
class Net(nn.Module):
    def __init__(s, b=BASE, n=5):
        super().__init__(); w = [b, b * 2, b * 4, b * 8, b * 8]
        blk = lambda i, o: nn.Sequential(nn.Conv2d(i, o, 3, padding=1), nn.GroupNorm(8, o), nn.ReLU(), nn.Conv2d(o, o, 3, padding=1), nn.GroupNorm(8, o), nn.ReLU())
        s.d = nn.ModuleList(blk(i, o) for i, o in zip([1] + w, w)); s.u = nn.ModuleList(blk(w[k] + w[k - 1], w[k - 1]) for k in range(len(w) - 1, 0, -1)); s.o = nn.Conv2d(b, n, 1)
    def forward(s, x):
        h = []
        for k, m in enumerate(s.d): x = m(x if k == 0 else F.max_pool2d(x, 2)); h.append(x)
        for m, e in zip(s.u, h[-2::-1]): x = m(torch.cat([F.interpolate(x, scale_factor=2, mode="nearest"), e], 1))
        return s.o(x)
def batch(X, Y, rng):
    xs, ys = [], []
    for _ in range(BS):
        k = rng.integers(len(X)); y0, x0 = rng.integers(512 - CROP + 1), rng.integers(768 - CROP + 1); a, b = X[k][y0:y0 + CROP, x0:x0 + CROP], Y[k][y0:y0 + CROP, x0:x0 + CROP]
        if rng.random() < .5: a, b = a[:, ::-1], b[:, ::-1]
        a = np.clip(a, 0, 1) ** rng.uniform(.6, 1.6) * rng.uniform(.8, 1.2) + rng.uniform(-.1, .1) + rng.normal(0, rng.uniform(0, .05), a.shape)   # shadow, glow and noise
        xs.append(np.clip(a, 0, 1).astype(np.float32)); ys.append(b.copy())
    return torch.from_numpy(np.stack(xs))[:, None].to(dev), torch.from_numpy(np.stack(ys)).to(dev)

def train():
    X = {i: image(i) for i in DEV}; Y = {i: masks(i)["proofread"][::2, ::2].astype(np.int64) for i in DEV}; print("on", dev, "classes", np.unique(np.concatenate([np.unique(y) for y in Y.values()])), flush=True)
    for f in range(1 if SMOKE else 5):
        tr, te = [i for i in DEV if FOLD[i] != f], [i for i in DEV if FOLD[i] == f]; assert not {CL[i] for i in tr} & {CL[i] for i in te}
        if not SMOKE and all((OUT / f"{i}.npz").exists() for i in te): continue
        torch.manual_seed(f); rng = np.random.default_rng(f); net = Net().to(dev); opt = torch.optim.AdamW(net.parameters(), 1e-3, weight_decay=1e-4)
        sch = torch.optim.lr_scheduler.OneCycleLR(opt, 2e-3, total_steps=ITERS); t0 = time.time(); run = []
        for it in range(ITERS):
            x, y = batch([X[i] for i in tr], [Y[i] for i in tr], rng); lo = F.cross_entropy(net(x), y); opt.zero_grad(); lo.backward(); opt.step(); sch.step()
            if it % 100 == 0 or SMOKE and it % 10 == 9: run.append(round(lo.item(), 3)); print(f"fold {f} step {it} loss {run[-1]} {time.time() - t0:.0f}s", flush=True)
        net.eval(); acc = []
        with torch.no_grad():
            for i in te:
                x = torch.from_numpy(X[i])[None, None].to(dev); p = (net(x).softmax(1) + net(x.flip(-1)).flip(-1).softmax(1))[0].cpu().numpy() / 2
                acc.append((p.argmax(0) == Y[i]).mean())
                if not SMOKE: np.savez_compressed(OUT / f"{i}.npz", p=p.astype(np.float16))
        print(f"fold {f}: {len(tr)} training images, unseen pixel accuracy {np.mean(acc):.4f} (lowest {np.min(acc):.4f}), {time.time() - t0:.0f}s", flush=True)

def score():
    from scipy.stats import rankdata
    import pandas as pd
    M = ["model_1", "model_2", "model_3", "proofread"]; T, Q = [], []
    for i in DEV:
        p = np.log(np.clip(np.load(OUT / f"{i}.npz")["p"].astype(np.float32), 1e-3, 1)); L = masks(i)
        T.append([float(np.take_along_axis(p, L[m][::2, ::2][None].astype(np.int64), 0).mean()) for m in M]); Q.append([float((L[m] == L["proofread"]).mean()) for m in M])
    T, Q = np.array(T), np.array(Q); c = np.array([CL[i] for i in DEV]); u = np.unique(c); g = np.random.default_rng(0)
    S = json.load(open(R / "workspaces/will/sweep-lamella/scores.json")); perm = {i: np.random.default_rng(int(i[4:]) * 7919 + 13).permutation(4) for i in DEV}
    def saved(n): return np.array([[S[n][i][[key[i][s] for s in np.array(list("ABCD"))[perm[i]]].index(m)] for m in M] for i in DEV], float)
    E = saved("energy_l1"); z = lambda v: (v - v.mean(1, keepdims=True)) / (v.std(1, keepdims=True) + 1e-12)
    P = {"second opinion": T, "energy_l1": E, "both, plain sum": z(T) + z(E)}
    hit = {}
    for n, s in P.items(): t = s == s.max(1, keepdims=True); hit[n] = t[:, 3] / t.sum(1)
    B = g.integers(0, len(u), (4000, len(u))); per = lambda h: np.array([h[c == k].mean() for k in u]); ci = lambda v: "[{:+.2f}, {:+.2f}]".format(*np.quantile(v, [.025, .975]))
    b16 = np.array([BITS[i] == 16 for i in DEV]); print("PICK the corrected mask of 4 (luck .25): per image | each sequence once [95%] | gain on energy_l1 per sequence | 8-bit, 16-bit")
    for n, h in hit.items(): print(f"  {n:18s} {h.mean():.3f} | {per(h).mean():.3f} {ci(per(h)[B].mean(1))} | {(per(h) - per(hit['energy_l1'])).mean():+.3f} {ci((per(h) - per(hit['energy_l1']))[B].mean(1))} | {h[~b16].mean():.2f}, {h[b16].mean():.2f}")
    y = Q[:, :3].ravel(); bad = y < np.quantile(y, .25); gi = np.repeat(c, 3); ix = {k: np.flatnonzero(gi == k) for k in u}
    def auroc(s, b): r = rankdata(-s); n = b.sum(); return (r[b].sum() - n * (n + 1) / 2) / (n * (len(b) - n))
    d = R / "workspaces/will/overnight/design"; ms = pd.read_csv(d / "masks.csv.gz").set_index(["case", "source"]).mask_id; ids = [ms[(i, m)] for i in DEV for m in M[:3]]
    sc = pd.read_csv(d / "scores.csv.gz"); de = pd.read_csv(d / "designs.csv.gz")
    frag = sc[(sc.technique == "shape_frag") & (sc.n_others == 0)].set_index("mask_id").value.reindex(ids).to_numpy(); flat = de[(de.design == "flat") & (de.job == "spot") & (de.n_others == 0)].set_index("mask_id").score.reindex(ids).to_numpy()
    V = {"second opinion": T[:, :3].ravel(), "loose pieces": frag, "overnight one-mask judge": flat, "control: image's average second opinion": np.repeat(T[:, :3].mean(1), 3)}
    bs = [b for b in (np.concatenate([ix[k] for k in g.choice(u, len(u))]) for _ in range(2000)) if 0 < bad[b].sum() < len(b)]; bt = {n: np.array([auroc(v[b], bad[b]) for b in bs]) for n, v in V.items()}
    print(f"SPOT a bad mask on its own, {len(y)} given model masks, bad = worst quarter (under {np.quantile(y, .25):.4f}): AUROC [95%] | the 5 clearly bad ones (under 0.9747): how many in the lowest 20")
    for n, v in V.items(): print(f"  {n:40s} {auroc(v, bad):.2f} {ci(bt[n])} | {(y[np.argsort(v)[:20]] < .9747).sum()}")
    for n in list(V)[1:]: print(f"  second opinion minus {n}: {auroc(V['second opinion'], bad) - auroc(V[n], bad):+.2f} {ci(bt['second opinion'] - bt[n])}")
    with open(Path(__file__).with_name("scores.csv"), "w") as fh:
        w = csv.writer(fh); w.writerow(["case", "source", "second_opinion", "pixel_accuracy"]); [w.writerow([i, m, round(T[a, k], 6), round(Q[a, k], 6)]) for a, i in enumerate(DEV) for k, m in enumerate(M)]

if __name__ == "__main__": train() if "train" in sys.argv else score()
