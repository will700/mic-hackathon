# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "torch", "tifffile", "scipy"]
# ///
"""Lamella, the organisers' question (which of the 4 masks is the corrected one): can a small network LEARN to pick it, from the corrected masks of
other milling sequences? Scored on the 132 dev images in the 5 grouped folds of shared/splits/lamella_split.json (a sequence is never in train and test).
Never reads the holdout.

Three inputs, to tell 'drawing style' from 'fits the image':
  mask    the mask alone (one-hot, 5 classes). If this works, the network has learned how a person's mask LOOKS, not which mask is right.
  img     the mask and the image.
  set     the mask, the image, and the share of the other three masks giving each class at each pixel (a learned version of image fit).
  pool    as set but WITHOUT the image: a control. What it gets comes from the pattern of disagreement between the masks, not from the picture.
Each mask gets one number (the network's output averaged over a band around its borders, and for 'set' the disputed places); the 4 numbers of an image
are trained with a softmax so the corrected mask's is highest. Masks are scored one by one, so slot order cannot leak.

usage (repo root): uv run workspaces/will/judge100/learned_pick.py MODE [SEEDS] [EPOCHS]   -> data/_work/judge100/pick_MODE.csv, printed summary
"""
import csv, json, os, sys, time
import numpy as np, tifffile, torch, torch.nn as nn, torch.nn.functional as F

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
R = os.path.join(ROOT, "data/fibsem/")
OUT = os.path.join(ROOT, "data/_work/judge100"); os.makedirs(OUT, exist_ok=True)
MODE = sys.argv[1]; SEEDS = int(sys.argv[2]) if len(sys.argv) > 2 else 3; EPOCHS = int(sys.argv[3]) if len(sys.argv) > 3 else 120
ROLES = ["proofread", "model_1", "model_2", "model_3"]
SEED0 = int(os.environ.get("SEED0", "0"))   # first seed; later seeds go to their own file, compare.py reads them all
GROUP = os.environ.get("GROUP", "fold")     # fold: the 5 grouped dev folds; bits: train on the 8-bit images only, score the 16-bit ones (another detector: a harder test)
dev = torch.device("cuda")


def load():
    split = json.load(open(os.path.join(ROOT, "shared/splits/lamella_split.json")))
    rows = {r["image_id"]: r for r in csv.DictReader(open(R + "data.csv"))}
    key = {r["image_id"]: r for r in csv.DictReader(open(R + "key.csv"))}
    seq = {i: c["cluster_id"] for c in split["clusters"] for i in c["ids"]}; bits = {i: c["bits"] for c in split["clusters"] for i in c["ids"]}
    fold = {i: int(f.split("_")[1]) for f, ids in split["dev_folds"].items() for i in ids}
    assert all(len({fold[i] for i in c["ids"] if i in fold}) <= 1 for c in split["clusters"]), "a sequence is split across folds"
    data = {}
    for i in sorted(split["dev"]):
        im = tifffile.imread(R + rows[i]["image"]).astype(np.float32)
        if im.ndim == 3: im = im[..., 0]
        lo, hi = np.percentile(im, [1, 99]); im = np.clip((im - lo) / max(hi - lo, 1e-6), 0, 1).astype(np.float32)
        slot = {key[i][s]: s for s in "ABCD"}
        ms = np.stack([tifffile.imread(R + rows[i]["label_" + slot[r]]) for r in ROLES]).astype(np.uint8)   # index 0 = proofread, shuffled before every use
        data[i] = (im, ms)
    if GROUP == "bits": fold = {i: 0 if bits[i] == 16 else 1 for i in data}
    return data, seq, bits, fold


class Net(nn.Module):
    def __init__(self, cin):
        super().__init__()
        def blk(a, b, s=1, d=1): return nn.Sequential(nn.Conv2d(a, b, 3, s, d, dilation=d), nn.GroupNorm(8, b), nn.SiLU())
        self.f = nn.Sequential(blk(cin, 32), blk(32, 32), blk(32, 64, 2), blk(64, 64), blk(64, 96, 2), blk(96, 96), blk(96, 128, 2), blk(128, 128, d=2), blk(128, 128, d=2),
                               nn.Dropout2d(0.1), nn.Conv2d(128, 1, 1))

    def forward(self, x, w):   # x: B,C,H,W ; w: B,1,H,W pooling weight -> B scores
        y = self.f(x); w = F.adaptive_avg_pool2d(w, y.shape[-2:])
        return (y * w).flatten(1).sum(1) / w.flatten(1).sum(1).clamp_min(1e-6)


def feats(im, ms):
    """im: H,W float (GPU); ms: 4,H,W long (GPU) -> x: 4,C,H,W and w: 4,1,H,W"""
    oh = F.one_hot(ms, 5).permute(0, 3, 1, 2).float()
    b = torch.zeros_like(ms, dtype=torch.bool); b[:, :-1] |= ms[:, :-1] != ms[:, 1:]; b[:, :, :-1] |= ms[:, :, :-1] != ms[:, :, 1:]
    w = F.max_pool2d(b[:, None].float(), 17, 1, 8)
    xs = [oh]
    if MODE in ("img", "set"): xs.append(im[None, None].expand(len(ms), 1, -1, -1))
    if MODE in ("set", "pool"):
        xs.append((oh.sum(0, keepdim=True) - oh) / (len(ms) - 1))
        dis = (ms != ms[:1]).any(0)[None, None].float()
        w = torch.maximum(w, F.max_pool2d(dis, 17, 1, 8).expand(len(ms), 1, -1, -1))
    return torch.cat(xs, 1), w


def run_fold(data, tr, te, seed, return_net=False):
    torch.manual_seed(seed); rng = np.random.default_rng(seed)
    cin = {"mask": 5, "img": 6, "set": 11, "pool": 10}[MODE]
    net = Net(cin).to(dev).to(memory_format=torch.channels_last)
    opt = torch.optim.AdamW(net.parameters(), 2e-3, weight_decay=1e-2)
    steps = EPOCHS * (len(tr) // 6 + 1); sched = torch.optim.lr_scheduler.OneCycleLR(opt, 2e-3, total_steps=steps)
    gpu = {i: (torch.from_numpy(data[i][0]).to(dev), torch.from_numpy(data[i][1]).to(dev).long()) for i in tr + te}
    CH, CW = 512, 768
    net.train()
    for step in range(steps):
        xs, ws, ys = [], [], []
        for i in rng.choice(tr, 6, replace=False):
            im, ms = gpu[i]; H, W = im.shape
            y0, x0 = rng.integers(0, H - CH + 1), rng.integers(0, W - CW + 1)
            im, ms = im[y0:y0 + CH, x0:x0 + CW], ms[:, y0:y0 + CH, x0:x0 + CW]
            if rng.random() < 0.5: im, ms = im.flip(-1), ms.flip(-1)
            p = torch.from_numpy(rng.permutation(4)).to(dev)
            x, w = feats(im, ms[p]); xs.append(x); ws.append(w); ys.append(int((p == 0).nonzero()))
        with torch.autocast("cuda", dtype=torch.bfloat16):
            s = net(torch.cat(xs).contiguous(memory_format=torch.channels_last), torch.cat(ws))
        loss = F.cross_entropy(s.float().view(-1, 4), torch.tensor(ys, device=dev))
        opt.zero_grad(set_to_none=True); loss.backward(); opt.step(); sched.step()
    net.eval(); out = {}
    if return_net: return net
    with torch.no_grad(), torch.autocast("cuda", dtype=torch.bfloat16):
        for i in te:
            im, ms = gpu[i]; s = 0; s3 = 0   # s3: the 3 model masks alone, as a lab without a corrected mask has them
            for fl in (False, True):
                x, w = feats(im.flip(-1) if fl else im, ms.flip(-1) if fl else ms); s = s + net(x.contiguous(memory_format=torch.channels_last), w).float()
                x, w = feats(im.flip(-1) if fl else im, (ms.flip(-1) if fl else ms)[1:]); s3 = s3 + net(x.contiguous(memory_format=torch.channels_last), w).float()
            out[i] = np.concatenate([(s / 2).cpu().numpy(), (s3 / 2).cpu().numpy()])
    return out


if __name__ == "__main__":
    t0 = time.time(); data, seq, bits, fold = load(); ids = sorted(data); print(f"loaded {len(ids)} dev images in {time.time() - t0:.0f}s", flush=True)
    if GROUP == "bits": ids = [i for i in ids if bits[i] == 16]; all_ids = sorted(data)
    scores = {i: [] for i in ids}
    NF = len(set(fold.values())); print("folds:", NF, "sizes", np.bincount([fold[i] for i in ids]).tolist(), flush=True)
    for seed in range(SEED0, SEED0 + SEEDS):
        for k in range(1 if GROUP == "bits" else NF):
            pool = all_ids if GROUP == "bits" else ids; tr = [i for i in pool if fold[i] != k]; te = [i for i in pool if fold[i] == k]
            for i, s in run_fold(data, tr, te, seed * 10 + k).items(): scores[i].append(s)
            print(f"seed {seed} fold {k} done {time.time() - t0:.0f}s", flush=True)
        ok = np.array([int(np.argmax(scores[i][-1][:4]) == 0) for i in ids])
        ps = np.mean([np.mean([o for o, i in zip(ok, ids) if seq[i] == c]) for c in sorted({seq[i] for i in ids})])
        print(f"  seed {seed}: corrected mask first {100 * ok.mean():.1f}% per image, {100 * ps:.1f}% per sequence", flush=True)
    with open(os.path.join(OUT, f"pick_{MODE}{'_bits' if GROUP == 'bits' else ''}{f'_s{SEED0}' if SEED0 else ''}.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["image_id", "sequence", "bits", "fold", "seed"] + ROLES + ["three_" + r for r in ROLES[1:]])
        for i in ids:
            for sd, s in enumerate(scores[i]): w.writerow([i, seq[i], bits[i], fold[i], SEED0 + sd] + [f"{v:.4f}" for v in s])
    mean = {i: np.mean(scores[i], 0)[:4] for i in ids}; ok = np.array([int(np.argmax(mean[i]) == 0) for i in ids]); seqs = sorted({seq[i] for i in ids})
    per = np.array([np.mean([o for o, i in zip(ok, ids) if seq[i] == c]) for c in seqs]); rng = np.random.default_rng(0)
    bs = [per[rng.integers(0, len(per), len(per))].mean() for _ in range(5000)]
    print(f"MODE {MODE}, seeds averaged: corrected mask first {100 * ok.mean():.1f}% per image; per sequence {100 * per.mean():.1f}% "
          f"({100 * np.percentile(bs, 2.5):.0f} to {100 * np.percentile(bs, 97.5):.0f}); 8-bit {100 * np.mean([o for o, i in zip(ok, ids) if bits[i] == 8]):.1f}%, "
          f"16-bit {100 * np.mean([o for o, i in zip(ok, ids) if bits[i] == 16]):.1f}%")
    pick = np.bincount([int(np.argmax(mean[i])) for i in ids], minlength=4); print("first place goes to:", dict(zip(ROLES, pick.tolist())))
