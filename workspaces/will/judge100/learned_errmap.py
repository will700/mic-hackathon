# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "torch", "tifffile", "scipy"]
# ///
"""Lamella: a network that predicts WHERE each mask is wrong, trained on the corrected masks of other milling sequences (5 grouped dev folds; never the
holdout). learned_pick.py learns from one answer per image; this learns from every disputed pixel (is this mask's label here the corrected one?), which is
about a thousand times more signal, and gives three things at once:
  order    a mask's score = minus its predicted number of wrong pixels; the corrected mask should come first
  quality  predicted share of wrong pixels, against the true share (model masks)
  map      predicted wrong places, against the true ones (area under the curve inside the disputed places)
MODE 'set': the network sees the image, the mask and the share of the other masks giving each class (needs 3+ masks). Trained and scored only where the
masks disagree (a mask can only be wrong against the corrected one there, as the corrected one is in the set).
MODE 'one': the network sees the image and one mask only; trained and scored in a band around the mask's borders and wherever it is wrong.
EXTRA=1 adds, in training only, pools without the corrected mask (the 3 model masks), so the network also learns the case a lab has.

usage (repo root): uv run workspaces/will/judge100/learned_errmap.py MODE [SEEDS] [EPOCHS]  -> data/_work/judge100/err_MODE.csv
"""
import csv, os, sys, time
import numpy as np, torch, torch.nn as nn, torch.nn.functional as F

sys.argv_backup = sys.argv[:]; MODE_ = sys.argv[1]; _a = sys.argv[2:]; sys.argv = [sys.argv[0], "set"] + _a   # learned_pick reads argv: give it a valid mode
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import learned_pick as LP  # noqa: E402  (data loading, folds, roles)
MODE = MODE_; SEEDS, EPOCHS, OUT, ROLES, dev = LP.SEEDS, LP.EPOCHS, LP.OUT, LP.ROLES, LP.dev
TAG = os.environ.get("TAG", MODE); LISTW = float(os.environ.get("LISTW", "0"))   # weight of the which-is-corrected loss beside the per-pixel loss


class UNet(nn.Module):
    def __init__(self, cin, w=(32, 64, 96, 128)):
        super().__init__()
        def blk(a, b): return nn.Sequential(nn.Conv2d(a, b, 3, 1, 1), nn.GroupNorm(8, b), nn.SiLU(), nn.Conv2d(b, b, 3, 1, 1), nn.GroupNorm(8, b), nn.SiLU())
        self.e = nn.ModuleList([blk(a, b) for a, b in zip((cin,) + w[:-1], w)])
        self.d = nn.ModuleList([blk(a + b, b) for a, b in zip(w[:0:-1], w[-2::-1])])
        self.o = nn.Conv2d(w[0], 2, 1)   # 0: is this pixel wrong; 1: a score map, averaged over the judged region into one number per mask

    def forward(self, x):
        sk = []
        for i, e in enumerate(self.e):
            x = e(x if i == 0 else F.avg_pool2d(x, 2)); sk.append(x)
        for d, s in zip(self.d, sk[-2::-1]):
            x = d(torch.cat([F.interpolate(x, size=s.shape[-2:], mode="bilinear", align_corners=False), s], 1))
        return self.o(x)


def feats(im, ms):
    """im: H,W ; ms: n,H,W long -> x: n,C,H,W ; region: n,H,W bool (where the mask is judged)"""
    n = len(ms); oh = F.one_hot(ms, 5).permute(0, 3, 1, 2).float(); xs = [oh, im[None, None].expand(n, 1, -1, -1)]
    if MODE == "set":
        xs.append((oh.sum(0, keepdim=True) - oh) / (n - 1)); region = (ms != ms[:1]).any(0)[None].expand(n, -1, -1)
    else:
        b = torch.zeros_like(ms, dtype=torch.bool); b[:, :-1] |= ms[:, :-1] != ms[:, 1:]; b[:, :, :-1] |= ms[:, :, :-1] != ms[:, :, 1:]
        region = F.max_pool2d(b[:, None].float(), 33, 1, 16)[:, 0] > 0
    return torch.cat(xs, 1), region


def auc(score, label):   # area under the curve by ranks, on the GPU
    n1 = label.sum(); n0 = label.numel() - n1
    if n1 == 0 or n0 == 0: return float("nan")
    r = torch.empty_like(score); o = torch.argsort(score); r[o] = torch.arange(1, len(score) + 1, device=score.device, dtype=score.dtype)
    return float((r[label].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def run_fold(data, tr, te, seed):
    torch.manual_seed(seed); rng = np.random.default_rng(seed)
    net = UNet(11 if MODE == "set" else 6).to(dev).to(memory_format=torch.channels_last)
    opt = torch.optim.AdamW(net.parameters(), 2e-3, weight_decay=1e-2)
    steps = EPOCHS * (len(tr) // 4 + 1); sched = torch.optim.lr_scheduler.OneCycleLR(opt, 2e-3, total_steps=steps)
    gpu = {i: (torch.from_numpy(data[i][0]).to(dev), torch.from_numpy(data[i][1]).to(dev).long()) for i in tr + te}
    CH, CW = 512, 768; extra = os.environ.get("EXTRA") == "1"
    net.train()
    for step in range(steps):
        xs, rs, ys, full = [], [], [], []
        for i in rng.choice(tr, 4, replace=False):
            im, ms = gpu[i]; H, W = im.shape; y0, x0 = rng.integers(0, H - CH + 1), rng.integers(0, W - CW + 1)
            im, ms = im[y0:y0 + CH, x0:x0 + CW], ms[:, y0:y0 + CH, x0:x0 + CW]
            if rng.random() < 0.5: im, ms = im.flip(-1), ms.flip(-1)
            truth = ms[0]; pool = ms[1:] if (extra and rng.random() < 0.5) else ms   # index 0 is the corrected mask
            x, region = feats(im, pool); err = pool != truth[None]
            if MODE == "one": region = region | err
            xs.append(x); rs.append(region); ys.append(err); full.append(len(pool) == 4)
        x, region, err = torch.cat(xs), torch.cat(rs), torch.cat(ys)
        with torch.autocast("cuda", dtype=torch.bfloat16):
            lg = net(x.contiguous(memory_format=torch.channels_last))
        lg = lg.float(); loss = F.binary_cross_entropy_with_logits(lg[:, 0][region], err[region].float()) if region.any() else lg.sum() * 0
        if LISTW:   # the 4 masks of an image: the corrected one (index 0) should get the highest score
            sc = (lg[:, 1] * region).flatten(1).sum(1) / region.flatten(1).sum(1).clamp_min(1); a = 0
            for n, fl in zip([len(r) for r in rs], full):
                if fl: loss = loss + LISTW * F.cross_entropy(sc[a:a + n][None], torch.zeros(1, dtype=torch.long, device=dev)) / sum(full)
                a += n
        opt.zero_grad(set_to_none=True); loss.backward(); opt.step(); sched.step()
    net.eval(); out = {}
    with torch.no_grad(), torch.autocast("cuda", dtype=torch.bfloat16):
        for i in te:
            im, ms = gpu[i]; truth = ms[0]; res = {}
            for name, pool in (("four", ms), ("three", ms[1:])):   # with the corrected mask in the set (the organisers' question), and the 3 model masks alone (a lab's case)
                if MODE == "one" and name == "three": continue
                p = 0; sc = 0
                for fl in (False, True):
                    x, region = feats(im.flip(-1) if fl else im, pool.flip(-1) if fl else pool)
                    lg = net(x.contiguous(memory_format=torch.channels_last)).float(); q = torch.sigmoid(lg[:, 0]); p = p + (q.flip(-1) if fl else q) / 2
                    sc = sc + (lg[:, 1] * region).flatten(1).sum(1) / region.flatten(1).sum(1).clamp_min(1) / 2
                    if not fl: reg = region
                err = pool != truth[None]; rows = []
                for k in range(len(pool)):
                    pk, rk, ek = p[k], reg[k], err[k]
                    rows.append((float(pk[rk].sum()), int(ek.sum()), int(rk.sum()), auc(pk[rk], ek[rk]), int((ek & ~rk).sum()), float(sc[k])))
                res[name] = rows
            out[i] = res
    return out


if __name__ == "__main__":
    t0 = time.time(); data, seq, bits, fold = LP.load(); ids = sorted(data); print(f"loaded {len(ids)} dev images in {time.time() - t0:.0f}s, mode {MODE}", flush=True)
    f = open(os.path.join(OUT, f"err_{TAG}.csv"), "w", newline=""); w = csv.writer(f)
    w.writerow(["image_id", "sequence", "bits", "fold", "seed", "pool", "role", "pred_wrong", "true_wrong", "region", "map_auc", "wrong_outside_region", "list_score"])
    for seed in range(SEEDS):
        ok = {}
        for k in range(5):
            tr = [i for i in ids if fold[i] != k]; te = [i for i in ids if fold[i] == k]
            for i, res in run_fold(data, tr, te, seed * 10 + k).items():
                for name, rows in res.items():
                    roles = ROLES if name == "four" else ROLES[1:]
                    for r, row in zip(roles, rows): w.writerow([i, seq[i], bits[i], fold[i], seed, name, r, f"{row[0]:.2f}", row[1], row[2], f"{row[3]:.4f}", row[4], f"{row[5]:.4f}"])
                ok[i] = int(np.argmax([r[5] for r in res["four"]]) == 0) if LISTW else int(np.argmin([r[0] for r in res["four"]]) == 0)
            f.flush(); print(f"seed {seed} fold {k} done {time.time() - t0:.0f}s", flush=True)
        o = np.array([ok[i] for i in ids]); ps = np.mean([np.mean([ok[i] for i in ids if seq[i] == c]) for c in sorted({seq[i] for i in ids})])
        print(f"  seed {seed}: corrected mask first {100 * o.mean():.1f}% per image, {100 * ps:.1f}% per sequence", flush=True)
    f.close()
