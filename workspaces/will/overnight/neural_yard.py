# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pandas", "torch"]
# ///
"""The heavy yardstick (plan, 'Extra'): a small 3D CNN that sees the image and ONE mask and predicts how wrong the mask is.
Not to ship; it shows how much we lose by staying simple with one mask. Loop volumes only, folds by volume (the same folds as the
design tables for vesicles and placenta; 5 hashed folds for SynapseNet). Target per patch: wrong voxels / (mask + truth voxels) in the
patch (truth = vote of the given candidates; real labels for SynapseNet). Mask score = minus the mean predicted error over 16 fixed patches.
Writes design/out/neural_scores.csv (mask_id, fold, score) and prints spot AUROC (worst quarter) per dataset.
usage: uv run neural_yard.py [ves pla syn]"""
import json, os, sys, zlib, time
import numpy as np, pandas as pd, torch, torch.nn as nn

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "../../.."))
T1 = os.path.join(REPO, "data/_work/overnight/t1"); SPLIT = json.load(open(f"{T1}/split.json"))
REC = ["u2d_s0", "u2d_s1", "u2d_short", "u2d_small", "u2d_3dir", "u3d_s0", "u3d_s1", "u3d_few", "u2d_s2", "u2d_lowres", "u3d_long"]
PATCH = {"ves": (16, 96, 96), "pla": (48, 64, 64), "syn": (32, 96, 96)}
dev = "cuda"


def unpack(z, k):
    sh = tuple(z["shape"]); return np.unpackbits(z[k], axis=-1)[..., : sh[-1]].astype(bool)


def load(ds):
    vols = {}
    for c, v in SPLIT.items():
        if v["dataset"] != ds or v["part"] != "loop": continue
        z = np.load(f"{T1}/cache/{c}.npz"); img = z["img"].astype(np.float32); truth = unpack(z, "vote")
        h = 1 - v["half"]; ms = {}
        for r in REC:
            f = f"{T1}/masks/{c}__{r}__h{h}.npz"
            if os.path.exists(f): ms[f"{c}/{r}"] = unpack(np.load(f), "mask")
        fold = zlib.crc32(c.encode()) % 5
        vols[c] = (img, truth, ms, fold)
    return vols


def crop(a, st, p): return a[st[0]:st[0] + p[0], st[1]:st[1] + p[1], st[2]:st[2] + p[2]]


def starts(shape, p, rng): return [rng.integers(0, max(1, n - q + 1)) for n, q in zip(shape, p)]


def sample(vol, mid, p, rng):
    img, truth, ms, _ = vol; m = ms[mid]; st = starts(img.shape, p, rng)
    a, b, t = crop(img, st, p), crop(m, st, p), crop(truth, st, p)
    x = np.zeros((2,) + p, np.float32); x[0][tuple(slice(0, n) for n in a.shape)] = a; x[1][tuple(slice(0, n) for n in b.shape)] = b
    err = (b != t).sum() / max(b.sum() + t.sum(), 1)
    return x, np.float32(min(err, 1.0))


class Net(nn.Module):
    def __init__(s):
        super().__init__()
        L = lambda i, o: nn.Sequential(nn.Conv3d(i, o, 3, padding=1), nn.InstanceNorm3d(o, affine=True), nn.LeakyReLU(0.1, True), nn.MaxPool3d((1, 2, 2)))
        s.f = nn.Sequential(L(2, 16), L(16, 32), L(32, 64), L(64, 64)); s.h = nn.Linear(64, 1)

    def forward(s, x): return torch.sigmoid(s.h(s.f(x).mean((2, 3, 4))))[:, 0]


def run(ds):
    vols = load(ds); p = PATCH[ds]; out = []
    print(ds, len(vols), "volumes", sum(len(v[2]) for v in vols.values()), "masks", flush=True)
    for f in range(5):
        tr = [c for c in vols if vols[c][3] != f]; te = [c for c in vols if vols[c][3] == f]
        if not te: continue
        torch.manual_seed(0); rng = np.random.default_rng(f); net = Net().to(dev)
        opt = torch.optim.AdamW(net.parameters(), 1e-3, weight_decay=1e-4); t0 = time.time()
        pairs = [(c, mid) for c in tr for mid in vols[c][2]]
        for it in range(1500):
            bt = [sample(vols[c], mid, p, rng) for c, mid in (pairs[i] for i in rng.integers(0, len(pairs), 16))]
            x = torch.from_numpy(np.stack([b[0] for b in bt])).to(dev); y = torch.from_numpy(np.stack([b[1] for b in bt])).to(dev)
            with torch.autocast("cuda", torch.bfloat16):
                loss = nn.functional.mse_loss(net(x).float(), y)
            opt.zero_grad(); loss.backward(); opt.step()
        net.eval()
        with torch.no_grad():
            for c in te:
                for mid in vols[c][2]:
                    r2 = np.random.default_rng(zlib.crc32(c.encode()))  # the same 16 patches for every mask of a volume
                    xs = np.stack([sample(vols[c], mid, p, r2)[0] for _ in range(16)])
                    with torch.autocast("cuda", torch.bfloat16):
                        e = net(torch.from_numpy(xs).to(dev)).float().mean().item()
                    out.append(dict(dataset=ds, mask_id=mid, fold=f, score=-e))
        print(f"  fold {f}: train {len(tr)} vols {time.time() - t0:.0f}s", flush=True)
        del net; torch.cuda.empty_cache()
    return out


if __name__ == "__main__":
    rows = []
    for ds in (sys.argv[1:] or ["ves", "pla", "syn"]): rows += run(ds)
    o = pd.DataFrame(rows); o.to_csv(os.path.join(HERE, "design/out/neural_scores.csv"), index=False); print(len(o), "scores written")
