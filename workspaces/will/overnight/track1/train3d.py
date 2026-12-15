# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "torch"]
# ///
"""Track 1: train segmentation models with different recipes on the VOTE of the given candidates, predict volumes the model never saw.

usage: uv run train3d.py DATASET [RECIPE ...]      DATASET = ves | pla
For each recipe and each training half h (0/1): train on loop volumes of half h, predict the other loop half, the sealed
volumes and the labelled volumes (never trained on). Outputs data/_work/overnight/t1/masks/{case}__{recipe}__h{h}.npz
(packed mask + probability as uint8), resumable (skips finished recipe/half). Recipes differ in ONE thing where possible:
  u2d_s0 / u2d_s1   2D slice-by-slice (xy), seed pair
  u2d_short         same, 1/10 of the training
  u2d_small         same, 1/4 of the channels
  u2d_3dir          2D in xy, xz, yz, probabilities averaged
  u3d_s0 / u3d_s1   full 3D, seed pair (same volumes as u2d_s0: a one-thing pair)
  u3d_few           full 3D on 2 training volumes
"""
import json, os, sys, time
import numpy as np, torch, torch.nn as nn, torch.nn.functional as F

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../.."))
T1 = os.path.join(REPO, "data/_work/overnight/t1")
RECIPES = {
    "u2d_s0": dict(dim=2, seed=0, iters=3000, base=32),
    "u2d_s1": dict(dim=2, seed=1, iters=3000, base=32),
    "u2d_short": dict(dim=2, seed=0, iters=300, base=32),
    "u2d_small": dict(dim=2, seed=0, iters=3000, base=8),
    "u2d_3dir": dict(dim=2, seed=0, iters=3000, base=32, three=True),
    "u3d_s0": dict(dim=3, seed=0, iters=3000, base=16),
    "u3d_s1": dict(dim=3, seed=1, iters=3000, base=16),
    "u3d_few": dict(dim=3, seed=0, iters=1500, base=16, nvol=2),
    # added 23:40: more kinds of mistake
    "u2d_s2": dict(dim=2, seed=2, iters=3000, base=32),
    "u2d_lowres": dict(dim=2, seed=0, iters=3000, base=32, scale=2),
    "u3d_long": dict(dim=3, seed=0, iters=8000, base=16),
}
dev = "cuda"


def load(case):
    z = np.load(f"{T1}/cache/{case}.npz")
    sh = tuple(z["shape"])
    v = np.unpackbits(z["vote"], axis=-1)[..., : sh[-1]].astype(bool)
    return z["img"].astype(np.float32), v


class Block(nn.Module):
    def __init__(s, i, o, d):
        super().__init__()
        C, N = (nn.Conv2d, nn.InstanceNorm2d) if d == 2 else (nn.Conv3d, nn.InstanceNorm3d)
        s.f = nn.Sequential(C(i, o, 3, padding=1), N(o, affine=True), nn.LeakyReLU(0.1, True), C(o, o, 3, padding=1), N(o, affine=True), nn.LeakyReLU(0.1, True))

    def forward(s, x):
        return s.f(x)


class UNet(nn.Module):
    def __init__(s, d, base, pools):
        super().__init__()
        s.d, s.pools = d, pools
        ch = [base * 2 ** i for i in range(len(pools) + 1)]
        s.enc = nn.ModuleList([Block(1 if i == 0 else ch[i - 1], ch[i], d) for i in range(len(ch))])
        s.dec = nn.ModuleList([Block(ch[i] + ch[i + 1], ch[i], d) for i in range(len(ch) - 1)])
        s.out = (nn.Conv2d if d == 2 else nn.Conv3d)(ch[0], 1, 1)

    def forward(s, x):
        skips = []
        for i, e in enumerate(s.enc):
            x = e(x)
            if i < len(s.pools):
                skips.append(x)
                x = (F.max_pool2d if s.d == 2 else F.max_pool3d)(x, s.pools[i])
        for i in reversed(range(len(s.pools))):
            x = F.interpolate(x, size=skips[i].shape[2:], mode="nearest")
            x = s.dec[i](torch.cat([x, skips[i]], 1))
        return s.out(x)


def pad_to(a, mult):
    """Pad the last len(mult) axes of a numpy array up to multiples, reflect. Returns padded, original shape."""
    sh = a.shape[-len(mult):]
    pw = [(0, 0)] * (a.ndim - len(mult)) + [(0, (-n) % m) for n, m in zip(sh, mult)]
    return np.pad(a, pw, mode="reflect") if any(p[1] for p in pw) else a, sh


def sample2d(vols, rng, three, crop=256):
    img, lab = vols[rng.integers(len(vols))]
    ax = rng.integers(3) if three else 0
    i = rng.integers(img.shape[ax])
    a, b = np.take(img, i, ax), np.take(lab, i, ax)
    out_a = np.zeros((crop, crop), np.float32); out_b = np.zeros((crop, crop), np.float32); w = np.zeros((crop, crop), np.float32)
    h, wd = a.shape
    y0 = rng.integers(max(1, h - crop + 1)); x0 = rng.integers(max(1, wd - crop + 1))
    pa, pb = a[y0:y0 + crop, x0:x0 + crop], b[y0:y0 + crop, x0:x0 + crop]
    out_a[: pa.shape[0], : pa.shape[1]] = pa; out_b[: pb.shape[0], : pb.shape[1]] = pb; w[: pa.shape[0], : pa.shape[1]] = 1
    if rng.random() < .5: out_a, out_b, w = out_a[::-1], out_b[::-1], w[::-1]
    if rng.random() < .5: out_a, out_b, w = out_a[:, ::-1], out_b[:, ::-1], w[:, ::-1]
    return out_a.copy(), out_b.copy(), w.copy()


def sample3d(vols, rng, patch):
    img, lab = vols[rng.integers(len(vols))]
    sl = []
    for n, p in zip(img.shape, patch):
        s0 = rng.integers(max(1, n - p + 1)); sl.append(slice(s0, s0 + p))
    a, b = img[tuple(sl)], lab[tuple(sl)].astype(np.float32)
    pa = np.zeros(patch, np.float32); pb = np.zeros(patch, np.float32); w = np.zeros(patch, np.float32)
    pa[: a.shape[0], : a.shape[1], : a.shape[2]] = a; pb[: a.shape[0], : a.shape[1], : a.shape[2]] = b; w[: a.shape[0], : a.shape[1], : a.shape[2]] = 1
    for ax in (1, 2):
        if rng.random() < .5: pa, pb, w = np.flip(pa, ax), np.flip(pb, ax), np.flip(w, ax)
    return pa.copy(), pb.copy(), w.copy()


def loss_fn(logit, y, w):
    bce = (F.binary_cross_entropy_with_logits(logit, y, reduction="none") * w).sum() / w.sum().clamp(min=1)
    p = torch.sigmoid(logit) * w
    dice = 1 - (2 * (p * y).sum() + 1) / (p.sum() + (y * w).sum() + 1)
    return bce + dice


def train(ds, R, vols):
    torch.manual_seed(R["seed"]); rng = np.random.default_rng(R["seed"])
    if R["dim"] == 2:
        net = UNet(2, R["base"], [2, 2, 2, 2]).to(dev); bs = 16
    else:
        pools = [(1, 2, 2), (1, 2, 2), (2, 2, 2)] if ds == "ves" else [2, 2, 2]
        net = UNet(3, R["base"], pools).to(dev); bs = 4
        patch = (24, 128, 128) if ds == "ves" else (64, 96, 96)
    opt = torch.optim.AdamW(net.parameters(), 1e-3, weight_decay=1e-4)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, 2e-3, total_steps=R["iters"])
    t0 = time.time()
    for it in range(R["iters"]):
        if R["dim"] == 2:
            bt = [sample2d(vols, rng, R.get("three", False)) for _ in range(bs)]
        else:
            bt = [sample3d(vols, rng, patch) for _ in range(bs)]
        x, y, w = (torch.from_numpy(np.stack([b[k] for b in bt]))[:, None].to(dev) for k in range(3))
        x = x + 0.03 * torch.randn_like(x) * (torch.rand(len(x), *[1] * (x.ndim - 1), device=dev))  # mild noise aug
        with torch.autocast("cuda", torch.bfloat16):
            lo = loss_fn(net(x).float(), y, w)
        opt.zero_grad(); lo.backward(); opt.step(); sched.step()
        if it % 500 == 0 or it == R["iters"] - 1:
            print(f"  it {it} loss {lo.item():.4f} {time.time() - t0:.0f}s", flush=True)
    return net.eval()


@torch.no_grad()
def predict(net, R, ds, img):
    if R["dim"] == 2:
        axes = (0, 1, 2) if R.get("three") else (0,)
        acc = np.zeros(img.shape, np.float32)
        for ax in axes:
            v = np.moveaxis(img, ax, 0)
            vp, sh = pad_to(v, (16, 16))
            out = []
            for i in range(0, len(vp), 32):
                x = torch.from_numpy(np.ascontiguousarray(vp[i:i + 32]))[:, None].to(dev)
                with torch.autocast("cuda", torch.bfloat16):
                    out.append(torch.sigmoid(net(x).float())[:, 0, : sh[0], : sh[1]].cpu().numpy())
            acc += np.moveaxis(np.concatenate(out), 0, ax)
        return acc / len(axes)
    mult = (2, 8, 8) if ds == "ves" else (8, 8, 8)
    vp, sh = pad_to(img, mult)
    x = torch.from_numpy(np.ascontiguousarray(vp))[None, None].to(dev)
    with torch.autocast("cuda", torch.bfloat16):
        p = torch.sigmoid(net(x).float())[0, 0, : sh[0], : sh[1], : sh[2]].cpu().numpy()
    return p


def main():
    ds = sys.argv[1]
    recipes = sys.argv[2:] or list(RECIPES)
    split = json.load(open(f"{T1}/split.json"))
    cases = {c: v for c, v in split.items() if v["dataset"] == ds}
    os.makedirs(f"{T1}/masks", exist_ok=True)
    data = {c: load(c) for c, v in cases.items() if v["part"] != "excluded"}
    print(ds, len(data), "volumes loaded", flush=True)
    for rname in recipes:
        R = RECIPES[rname]
        for h in (0, 1):
            done = f"{T1}/masks/_done_{ds}_{rname}_h{h}"
            if os.path.exists(done):
                continue
            tr = sorted(c for c, v in cases.items() if v["part"] == "loop" and v["half"] == h)
            if "nvol" in R:
                tr = tr[: R["nvol"]]
            targets = sorted(c for c, v in cases.items() if v["part"] in ("sealed", "labelled") or (v["part"] == "loop" and v["half"] != h))
            print(f"{rname} h{h}: train {len(tr)} {tr}", flush=True)
            t0 = time.time()
            sc = R.get("scale", 1)
            ds_ = (lambda a: a[:, ::sc, ::sc]) if sc > 1 else (lambda a: a)
            net = train(ds, R, [(ds_(data[c][0]), ds_(data[c][1])) for c in tr])
            tt = time.time() - t0
            for c in targets:
                t1 = time.time()
                p = predict(net, R, ds, np.ascontiguousarray(ds_(data[c][0])))
                if sc > 1:
                    p = np.repeat(np.repeat(p, sc, 1), sc, 2)[:, : data[c][0].shape[1], : data[c][0].shape[2]]
                m = p >= 0.5
                np.savez_compressed(f"{T1}/masks/{c}__{rname}__h{h}.npz", mask=np.packbits(m, axis=-1), prob=(p * 255).astype(np.uint8),
                                    shape=np.array(m.shape), train=np.array(tr), train_s=tt, pred_s=time.time() - t1)
                v = data[c][1]
                dice = 2 * (m & v).sum() / (m.sum() + v.sum() + 1e-9)
                print(f"    {c} {cases[c]['part']} dice_vs_vote {dice:.3f}", flush=True)
            open(done, "w").write(f"{tt:.0f}\n")
            del net; torch.cuda.empty_cache()


if __name__ == "__main__":
    main()
