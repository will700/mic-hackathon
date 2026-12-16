# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "torch", "tifffile", "imagecodecs", "pandas", "scikit-learn", "onnx", "onnxruntime", "onnxscript"]
# ///
"""Workstation Job 2 (GPU): Train a 5-slice 2.5D U-Net distilled from Active-Region STAPLE soft targets
for 1-mask and 2-mask 3D quality assessment (vesicles + placenta).

Why:
  1. Shipped u2d_s0 sees only 1 single XY slice -> cannot distinguish 3D spherical vesicles from 2D noise.
     (Earlier u2d_3dir broke in train3d.py because 32x256 XZ/YZ slices were 88% zero-padded into InstanceNorm2d!)
  2. Shipped u2d_s0 trained on hard binary vote >= 1/3 -> loses voxel uncertainty; distilling from continuous
     Active-Region STAPLE posterior W_full in [0, 1] preserves calibrated uncertainty!
  3. Evaluates strictly out-of-sample on SEALED volumes (truth=vote) and ONCE on the 5+2 LABELLED volumes
     (real labels, NEVER trained on!), plus E22 own-model Accept bad-rate vs u2d_s0.
  4. Exports ONNX weights to outputs/ so the app can adopt them if they beat u2d_s0!

Usage (repo root):
  uv run workspaces/yoel/judge-audit/ws_ref_25d_staple.py --out workspaces/yoel/judge-audit/out_ref_25d
"""
import argparse, glob, json, os, pathlib, sys, time
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.metrics import roc_auc_score
import tifffile
import torch
import torch.nn as nn
import torch.nn.functional as F

REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "workspaces/will/overnight/track1"))
sys.path.insert(0, str(REPO / "workspaces/will/dayrun"))
sys.path.insert(0, str(REPO / "workspaces/will/dayrun/e1"))


def staple_soft_target(masks: list[np.ndarray], n_iter: int = 25, bg_cap: float = 2.0) -> np.ndarray:
    """Exact Active-Region STAPLE posterior probability volume W_full in [0, 1]."""
    n = len(masks)
    code = np.zeros(masks[0].shape, dtype=np.uint16)
    for j, m in enumerate(masks):
        code |= (m.astype(np.uint16) << j)
    counts = np.bincount(code.ravel(), minlength=1 << n).astype(np.float64)
    cs = np.arange(1 << n, dtype=np.uint16)[:, None]
    B = ((cs >> np.arange(n, dtype=np.uint16)[None, :]) & 1).astype(np.float64)

    nz = counts > 0
    cnt = counts[nz].copy(); Bm = B[nz]
    if nz[0] and cnt[1:].sum() > 0:
        cnt[0] = min(cnt[0], bg_cap * cnt[1:].sum())
    tot = cnt.sum()
    p = np.full(n, 0.85, dtype=np.float64)
    q = np.full(n, 0.85, dtype=np.float64)
    pi = float(np.clip((cnt[:, None] * Bm).sum() / (tot * n + 1e-12), 1e-4, 1.0 - 1e-4))
    for _ in range(n_iter):
        lp1 = np.log(pi) + (Bm * np.log(p) + (1.0 - Bm) * np.log(1.0 - p)).sum(axis=1)
        lp0 = np.log(1.0 - pi) + (Bm * np.log(1.0 - q) + (1.0 - Bm) * np.log(q)).sum(axis=1)
        mx = np.maximum(lp1, lp0)
        W = np.exp(lp1 - mx) / (np.exp(lp1 - mx) + np.exp(lp0 - mx))
        w1 = (cnt * W).sum(); w0 = (cnt * (1.0 - W)).sum()
        pi = float(np.clip(w1 / (tot + 1e-12), 1e-4, 1.0 - 1e-4))
        p = np.clip(((cnt * W)[:, None] * Bm).sum(axis=0) / (w1 + 1.0) + 1e-4, 0.05, 0.9995)
        q = np.clip(((cnt * (1.0 - W))[:, None] * (1.0 - Bm)).sum(axis=0) / (w0 + 1.0) + 1e-4, 0.05, 0.9995)

    lp1_all = np.log(pi) + (B * np.log(p) + (1.0 - B) * np.log(1.0 - p)).sum(axis=1)
    lp0_all = np.log(1.0 - pi) + (B * np.log(1.0 - q) + (1.0 - B) * np.log(q)).sum(axis=1)
    mx = np.maximum(lp1_all, lp0_all)
    W_lut = (np.exp(lp1_all - mx) / (np.exp(lp1_all - mx) + np.exp(lp0_all - mx))).astype(np.float32)
    return W_lut[code]


class Block2D(nn.Module):
    def __init__(self, ci, co):
        super().__init__()
        self.f = nn.Sequential(
            nn.Conv2d(ci, co, 3, padding=1), nn.InstanceNorm2d(co, affine=True), nn.LeakyReLU(0.1, True),
            nn.Conv2d(co, co, 3, padding=1), nn.InstanceNorm2d(co, affine=True), nn.LeakyReLU(0.1, True),
        )
    def forward(self, x):
        return self.f(x)


class UNet25D(nn.Module):
    """5-slice 2.5D U-Net: takes [z-2, z-1, z, z+1, z+2] as 5 input channels -> predicts center slice z."""
    def __init__(self, in_ch=5, base=32):
        super().__init__()
        ch = [base * 2 ** i for i in range(5)]
        self.enc = nn.ModuleList([Block2D(in_ch if i == 0 else ch[i - 1], ch[i]) for i in range(5)])
        self.dec = nn.ModuleList([Block2D(ch[i] + ch[i + 1], ch[i]) for i in range(4)])
        self.out = nn.Conv2d(ch[0], 1, 1)

    def forward(self, x):
        skips = []
        for i, e in enumerate(self.enc):
            x = e(x)
            if i < 4:
                skips.append(x)
                x = F.max_pool2d(x, 2)
        for i in reversed(range(4)):
            x = F.interpolate(x, size=skips[i].shape[2:], mode="nearest")
            x = self.dec[i](torch.cat([x, skips[i]], 1))
        return self.out(x)


def make_25d_stack(img_3d: np.ndarray, z: int, k: int = 2) -> np.ndarray:
    Z = img_3d.shape[0]
    zs = [min(max(z + dz, 0), Z - 1) for dz in range(-k, k + 1)]
    return img_3d[zs]  # (2k+1, H, W)


def sample_25d(vols, rng, crop=256, k=2):
    img, target = vols[rng.integers(len(vols))]
    z = rng.integers(img.shape[0])
    a = make_25d_stack(img, z, k)  # (5, H, W)
    b = target[z]                  # (H, W) float in [0, 1]
    C, h, wd = a.shape
    out_a = np.zeros((C, crop, crop), np.float32)
    out_b = np.zeros((crop, crop), np.float32)
    w = np.zeros((crop, crop), np.float32)
    y0 = rng.integers(max(1, h - crop + 1)); x0 = rng.integers(max(1, wd - crop + 1))
    pa = a[:, y0:y0 + crop, x0:x0 + crop]; pb = b[y0:y0 + crop, x0:x0 + crop]
    out_a[:, :pa.shape[1], :pa.shape[2]] = pa
    out_b[:pb.shape[0], :pb.shape[1]] = pb
    w[:pb.shape[0], :pb.shape[1]] = 1.0
    if rng.random() < 0.5: out_a, out_b, w = out_a[:, ::-1], out_b[::-1], w[::-1]
    if rng.random() < 0.5: out_a, out_b, w = out_a[:, :, ::-1], out_b[:, ::-1], w[:, ::-1]
    if rng.random() < 0.5: out_a = out_a[::-1]  # Z-flip symmetry!
    return out_a.copy(), out_b.copy(), w.copy()


def loss_soft(logit, y, w):
    bce = (F.binary_cross_entropy_with_logits(logit, y, reduction="none") * w).sum() / w.sum().clamp(min=1)
    p = torch.sigmoid(logit) * w
    dice = 1.0 - (2.0 * (p * y).sum() + 1.0) / (p.sum() + (y * w).sum() + 1.0)
    return bce + dice


def train_25d(vols, seed=0, iters=3500, bs=16, base=32, dev="cuda"):
    torch.manual_seed(seed); rng = np.random.default_rng(seed)
    net = UNet25D(in_ch=5, base=base).to(dev)
    opt = torch.optim.AdamW(net.parameters(), 1e-3, weight_decay=1e-4)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, 2e-3, total_steps=iters)
    t0 = time.time()
    for it in range(iters):
        bt = [sample_25d(vols, rng) for _ in range(bs)]
        x = torch.from_numpy(np.stack([b[0] for b in bt])).to(dev)
        y = torch.from_numpy(np.stack([b[1] for b in bt]))[:, None].to(dev)
        w = torch.from_numpy(np.stack([b[2] for b in bt]))[:, None].to(dev)
        x = x + 0.03 * torch.randn_like(x) * torch.rand(len(x), 1, 1, 1, device=dev)
        with torch.autocast("cuda", torch.bfloat16):
            lo = loss_soft(net(x).float(), y, w)
        opt.zero_grad(); lo.backward(); opt.step(); sched.step()
        if it % 700 == 0 or it == iters - 1:
            print(f"    it {it:4d} loss {lo.item():.4f} ({time.time()-t0:.0f}s)", flush=True)
    return net.eval()


@torch.no_grad()
def predict_25d(net, img_3d: np.ndarray, dev="cuda", tta: bool = False) -> np.ndarray:
    Z, H, W = img_3d.shape
    pad_h = (-H) % 16; pad_w = (-W) % 16
    flips = [(), (1,), (2,), (1, 2)] if tta else [()]
    acc = np.zeros((Z, H, W), dtype=np.float32)
    for fl in flips:
        im = np.flip(img_3d, axis=fl) if fl else img_3d
        im_p = np.pad(im, [(0, 0), (0, pad_h), (0, pad_w)], mode="reflect") if (pad_h or pad_w) else im
        stacks = np.stack([make_25d_stack(im_p, z, 2) for z in range(Z)], axis=0)  # (Z, 5, Hp, Wp)
        outs = []
        for i in range(0, Z, 32):
            x = torch.from_numpy(np.ascontiguousarray(stacks[i:i + 32])).to(dev)
            with torch.autocast("cuda", torch.bfloat16):
                outs.append(torch.sigmoid(net(x).float())[:, 0, :H, :W].cpu().numpy())
        pr = np.concatenate(outs, axis=0)
        if fl:
            pr = np.flip(pr, axis=fl)
        acc += pr
    return acc / len(flips)


def soft_dice(m_bool, p):
    inter = float(p[m_bool].sum())
    denom = float(m_bool.sum()) + float(p.sum())
    return float(2.0 * inter / denom) if denom > 1e-9 else 1.0


def dice_bin(a, b):
    s = int(a.sum()) + int(b.sum())
    return float(2 * int((a & b).sum()) / s) if s else 1.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    out_dir = pathlib.Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    import train3d as T
    import evaluate as E
    from sam_checks import volume

    split = json.load(open(f"{T.T1}/split.json"))
    Q = E.truth_table().set_index("mask_id")
    md = ["# Workstation GPU Job: 5-Slice 2.5D STAPLE-Distilled Reference Model", ""]
    summary = {}

    for ds, name in (("ves", "vesicle"), ("pla", "placenta")):
        loop = sorted(c for c, v in split.items() if v["dataset"] == ds and v["part"] == "loop")
        sealed = sorted(c for c, v in split.items() if v["dataset"] == ds and v["part"] == "sealed")
        labelled = sorted(c for c, v in split.items() if v["dataset"] == ds and v["part"] == "labelled")
        print(f"\n=== {name.upper()}: building STAPLE soft targets on {len(loop)} loop vols ===", flush=True)

        # Build STAPLE soft targets ONLY on loop volumes (uses given masks of loop vols, ZERO labels!)
        vols = []
        for c in loop:
            img_c, vote_c = T.load(c)
            _, mdict = volume(c, name)
            gms = [(m > 0) for s, m in mdict.values() if s == "given"]
            if name == "vesicle" and len(gms) >= 3:
                # Active-region STAPLE soft target!
                tgt = staple_soft_target(gms)
                if tgt.shape != img_c.shape:
                    tgt = vote_c.astype(np.float32)
            else:
                # For placenta, one-sided bites mean soft average of given masks (or vote) is safer than unweighted STAPLE
                tgt = np.mean([m.astype(np.float32) for m in gms], axis=0) if gms else vote_c.astype(np.float32)
                if tgt.shape != img_c.shape:
                    tgt = vote_c.astype(np.float32)
            vols.append((img_c, tgt))

        net = train_25d(vols, seed=0, iters=3500, bs=16, base=32, dev="cuda")

        # Export ONNX (CPU-ready)
        net_cpu = net.cpu().eval()
        dummy = torch.zeros(1, 5, 128, 128)
        onnx_path = out_dir / f"{ds}_loop_u25d_staple.onnx"
        torch.onnx.export(net_cpu, dummy, str(onnx_path), input_names=["x"], output_names=["logit"],
                          dynamic_axes={"x": {0: "batch", 2: "h", 3: "w"}, "logit": {0: "batch", 2: "h", 3: "w"}}, opset_version=17)
        net = net.cuda().eval()

        # Evaluate on SEALED first (given + own models): lock ONE winning variant on sealed ONLY,
        # then score ONLY that single locked variant once on LABELLED (per Fred's overfitting audit!).
        # Also compute E22 own-model Accept bad-rate using evaluate.fair_line (never in-sample quantile).
        def score_part(c_list):
            rows = []
            for c in c_list:
                img_c, _ = T.load(c)
                p1 = predict_25d(net, img_c, tta=False)
                p4 = predict_25d(net, img_c, tta=True)
                r1 = p1 >= 0.5; r4 = p4 >= 0.5
                _, mdict = volume(c, name)
                for k, (src, m) in mdict.items():
                    if k not in Q.index: continue
                    mb = m > 0
                    if mb.shape != p1.shape:
                        mb = mb[::2, ::2, ::2][:p1.shape[0], :p1.shape[1], :p1.shape[2]]
                    q_true = float(Q.loc[k, "quality"])
                    d_h1 = dice_bin(mb, r1); d_s1 = soft_dice(mb, p1)
                    d_h4 = dice_bin(mb, r4); d_s4 = soft_dice(mb, p4)
                    ex = float((1.0 - p4[mb]).sum()); mi = float(p4[~mb].sum())
                    d_s4_th = d_s4 - (0.05 if name == "vesicle" else 0.0) * max(0.0, (ex - mi) / max(ex + mi, 1.0))
                    rows.append(dict(case=c, mask_id=k, source=src, q=q_true, h1=d_h1, s1=d_s1, h4=d_h4, s4=d_s4, s4_th=d_s4_th))
            return pd.DataFrame(rows)

        df_s = score_part(sealed)
        df_s.to_csv(out_dir / f"{name}_sealed_25d.csv", index=False)
        dg_s = df_s[df_s.source == "given"]
        do_s = df_s[df_s.source != "given"]

        # Fair bad line from loop+sealed given masks (never in-sample on eval split alone!)
        fair_cut = float(E.fair_line(name)) if hasattr(E, "fair_line") else float(Q[(Q.dataset == name) & (Q.source == "given") & Q.part.isin(["loop", "sealed"])].quality.quantile(0.25))
        variants = ("h1", "s1", "s4", "s4_th")
        sealed_sp = {v: float(dg_s.groupby("case").apply(lambda d: spearmanr(d[v], d.q).statistic, include_groups=False).mean()) for v in variants}
        chosen = max(variants, key=lambda v: sealed_sp[v])

        # Calibrate balanced Accept cut-off (10% bad target) on sealed GIVEN masks for the chosen variant
        bad_g_s = (dg_s.q < fair_cut).to_numpy()
        vals_g_s = dg_s[chosen].to_numpy()
        bal_cut = next((float(c) for c in np.sort(np.unique(vals_g_s)) if (vals_g_s >= c).sum() >= 5 and bad_g_s[vals_g_s >= c].mean() <= 0.10), 1.01)

        # Own-model E22 check on sealed (using the exact same fair_cut and bal_cut!)
        own_sp = float(do_s.groupby("case").apply(lambda d: spearmanr(d[chosen], d.q).statistic, include_groups=False).mean()) if len(do_s) else float("nan")
        own_acc_mask = (do_s[chosen].to_numpy() >= bal_cut) if len(do_s) else np.array([], bool)
        own_acc_rate = float(own_acc_mask.mean()) if len(do_s) else float("nan")
        own_bad_rate = float((do_s.q.to_numpy() < fair_cut)[own_acc_mask].mean()) if own_acc_mask.any() else 0.0

        # Score ONLY the single locked `chosen` variant ONCE on labelled (real labels)
        df_l = score_part(labelled)
        df_l.to_csv(out_dir / f"{name}_labelled_25d.csv", index=False)
        dg_l = df_l[df_l.source == "given"]
        lab_sp = float(dg_l.groupby("case").apply(lambda d: spearmanr(d[chosen], d.q).statistic, include_groups=False).mean())
        lab_spot = float(roc_auc_score((dg_l.q >= fair_cut).astype(int), dg_l[chosen])) if (dg_l.q < fair_cut).any() and (dg_l.q >= fair_cut).any() else float("nan")

        md.append(f"## {name.upper()} (locked variant on sealed: `{chosen}`, fair_cut={fair_cut:.3f}, bal_cut={bal_cut:.3f})")
        md.append(f"- **Sealed given ({len(sealed)} vols):** " + ", ".join(f"{v}={sealed_sp[v]:.3f}" for v in variants))
        md.append(f"- **Sealed OWN models E22 check ({len(do_s)} masks):** order={own_sp:.3f} | balanced Accept={100*own_acc_rate:.1f}% with **{100*own_bad_rate:.1f}% bad** (fair_cut={fair_cut:.3f})")
        md.append(f"- **Labelled given ({len(labelled)} vols, REAL labels, `{chosen}` ONLY):** order={lab_sp:.3f} | Spot AUROC={lab_spot:.3f}")
        res_block = dict(chosen=chosen, fair_cut=fair_cut, bal_cut=bal_cut, sealed_sp=sealed_sp, own_sp=own_sp, own_acc_rate=own_acc_rate, own_bad_rate=own_bad_rate, lab_sp=lab_sp, lab_spot=lab_spot)

        summary[name] = res_block
        md.append("")
        del net; torch.cuda.empty_cache()

    (out_dir / "report.md").write_text("\n".join(md) + "\n")
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2))
    print("\n".join(md))


if __name__ == "__main__":
    main()
