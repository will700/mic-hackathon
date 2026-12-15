# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "torch", "tifffile", "scipy"]
# ///
"""Track 1, lamella: models of different quality trained on four dev folds (proofread labels), predicting the fifth.

DEV ONLY (reads the sweep cache, which holds dev images only). Half resolution 512x768, 5 classes (0,1,2,3,4).
Output data/_work/overnight/t1/lam/{image_id}__{recipe}.npz (uint8 label map). Resumable per recipe/fold.
  l_s0 / l_s1    UNet, seed pair
  l_short        1/10 of the training
  l_small        1/4 of the channels
  l_lowres       trained and predicted at quarter resolution, upsampled (blocky borders)
  l_8bit         trained on 8-bit images only (shift on 16-bit)
  l_few          trained on one fold only
  l_noaug        no flips, no noise, no contrast jitter
"""
import csv, json, os, sys, time
import numpy as np, torch, torch.nn.functional as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from train3d import UNet  # noqa: E402

REPO = os.path.abspath(os.path.join(HERE, "../../../.."))
CACHE = os.path.join(REPO, "data/_work/sweep_lamella")
OUT = os.path.join(REPO, "data/_work/overnight/t1/lam")
SPLIT = json.load(open(os.path.join(REPO, "shared/splits/lamella_split.json")))
FOLD = {i: int(f.split("_")[1]) for f, ids in SPLIT["dev_folds"].items() for i in ids}
RECIPES = {
    "l_s0": dict(seed=0, iters=2500, base=32), "l_s1": dict(seed=1, iters=2500, base=32),
    "l_short": dict(seed=0, iters=250, base=32), "l_small": dict(seed=0, iters=2500, base=8),
    "l_lowres": dict(seed=0, iters=2500, base=32, scale=2), "l_8bit": dict(seed=0, iters=2500, base=32, only8=True),
    "l_few": dict(seed=0, iters=2500, base=32, onefold=True), "l_noaug": dict(seed=0, iters=2500, base=32, noaug=True),
}
CLS = np.array([0, 1, 2, 3, 4])
dev = "cuda"


def perm(i):
    return np.random.default_rng(int(i[4:]) * 7919 + 13).permutation(4)


def load_all():
    key = {r["image_id"]: r for r in csv.DictReader(open(os.path.join(REPO, "data/fibsem/key.csv")))}
    D = {}
    for i in sorted(FOLD):
        z = np.load(f"{CACHE}/{i}.npz")
        roles = np.array([key[i][s] for s in "ABCD"])[perm(i)]
        p = int(np.flatnonzero(roles == "proofread")[0])
        D[i] = (z["img"].astype(np.float32), z["L"][:, p].reshape(512, 768).astype(np.int64), int(z["bits"]))
    return D


def batch(items, rng, R, bs=12, crop=256):
    X, Y = [], []
    for _ in range(bs):
        img, lab, _b = items[rng.integers(len(items))]
        if R.get("scale"):
            img, lab = img[::2, ::2], lab[::2, ::2]
        h, w = img.shape; c = min(crop, h, w)
        y0, x0 = rng.integers(h - c + 1), rng.integers(w - c + 1)
        a, b = img[y0:y0 + c, x0:x0 + c], lab[y0:y0 + c, x0:x0 + c]
        if not R.get("noaug"):
            if rng.random() < .5: a, b = a[:, ::-1], b[:, ::-1]
            a = np.clip(a * rng.uniform(.8, 1.2) + rng.uniform(-.1, .1) + rng.normal(0, .02, a.shape), 0, 1)
        X.append(np.ascontiguousarray(a, dtype=np.float32)); Y.append(np.ascontiguousarray(b))
    return torch.from_numpy(np.stack(X))[:, None].to(dev), torch.from_numpy(np.stack(Y)).to(dev)


def main():
    D = load_all()
    os.makedirs(OUT, exist_ok=True)
    for rn in (sys.argv[1:] or list(RECIPES)):
        R = RECIPES[rn]
        for f in range(5):
            done = f"{OUT}/_done_{rn}_f{f}"
            if os.path.exists(done):
                continue
            tr = [i for i in D if FOLD[i] != f]
            if R.get("onefold"):
                tr = [i for i in D if FOLD[i] == (f + 1) % 5]
            if R.get("only8"):
                tr = [i for i in tr if D[i][2] == 8]
            torch.manual_seed(R["seed"]); rng = np.random.default_rng(R["seed"] * 100 + f)
            net = UNet(2, R["base"], [2, 2, 2, 2]).to(dev)
            # 5 output classes: swap the head
            net.out = torch.nn.Conv2d(R["base"], 5, 1).to(dev)
            opt = torch.optim.AdamW(net.parameters(), 1e-3, weight_decay=1e-4)
            sch = torch.optim.lr_scheduler.OneCycleLR(opt, 2e-3, total_steps=R["iters"])
            items = [D[i] for i in tr]; t0 = time.time()
            for it in range(R["iters"]):
                x, y = batch(items, rng, R)
                with torch.autocast("cuda", torch.bfloat16):
                    lo = F.cross_entropy(net(x).float(), y)
                opt.zero_grad(); lo.backward(); opt.step(); sch.step()
            tt = time.time() - t0
            net.eval(); accs = []
            with torch.no_grad():
                for i in [i for i in D if FOLD[i] == f]:
                    img = D[i][0][::2, ::2] if R.get("scale") else D[i][0]
                    x = torch.from_numpy(np.ascontiguousarray(img))[None, None].to(dev)
                    with torch.autocast("cuda", torch.bfloat16):
                        lg = net(x).float()
                    if R.get("scale"):
                        lg = F.interpolate(lg, size=(512, 768), mode="nearest")
                    pred = lg.argmax(1)[0].cpu().numpy().astype(np.uint8)
                    np.savez_compressed(f"{OUT}/{i}__{rn}.npz", label=pred, train_s=tt, n_train=len(tr))
                    accs.append((pred == D[i][1]).mean())
            print(f"{rn} fold {f}: train {len(tr)} imgs {tt:.0f}s, pixel acc vs proofread {np.mean(accs):.3f}", flush=True)
            open(done, "w").write(f"{tt:.0f}\n")
            del net; torch.cuda.empty_cache()


if __name__ == "__main__":
    main()
