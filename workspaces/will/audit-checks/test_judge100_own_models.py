# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "torch", "tifffile", "scipy", "pandas", "scikit-learn"]
# ///
"""Test #1 (Fred's audit check on judge100): Do `pick_img` (single-mask!) and `pick_set` generalize to OUR OWN 8 trained lamella models?
Trains exact `learned_pick.py` Net (1 seed x 5 sequence-grouped dev folds, 100 epochs) strictly on the given 4 masks of the 4 training folds,
then scores on the held-out 5th fold's:
  (a) Given 4 masks (repro sanity check + 3 given model masks 1-mask Spot AUROC & 2-mask pairwise)
  (b) Own 8 trained lamella models ONLY (no proofread!): 1-mask Spot AUROC (fair OOF bad line), 2-mask pairwise accuracy, within-image Spearman!
  (c) Proofread + 3 random own trained models (20 draws/img) AND proofread vs all 8 own trained models (can it pick proofread over unseen model families?)
Never touches the 37 holdout images.

Usage (repo root):
  workspaces/will/tools/safe-run -m 24G -n audit-j100-own -- uv run workspaces/will/audit-checks/test_judge100_own_models.py [img|set|both]
"""
import csv, json, os, pathlib, sys, time
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.metrics import roc_auc_score
import tifffile
import torch
import torch.nn as nn
import torch.nn.functional as F

REPO = pathlib.Path(__file__).resolve().parents[3]
OUT = REPO / "workspaces/will/audit-checks"
OUT.mkdir(parents=True, exist_ok=True)
R = REPO / "data/fibsem"
ROLES = ["proofread", "model_1", "model_2", "model_3"]
LRECIPES = ["l_s0", "l_s1", "l_short", "l_small", "l_lowres", "l_8bit", "l_few", "l_noaug"]
dev = torch.device("cuda")


def load():
    split = json.loads((REPO / "shared/splits/lamella_split.json").read_text())
    rows = {r["image_id"]: r for r in csv.DictReader(open(R / "data.csv"))}
    key = {r["image_id"]: r for r in csv.DictReader(open(R / "key.csv"))}
    seq = {i: c["cluster_id"] for c in split["clusters"] for i in c["ids"]}
    bits = {i: c["bits"] for c in split["clusters"] for i in c["ids"]}
    fold = {i: int(f.split("_")[1]) for f, ids in split["dev_folds"].items() for i in ids}
    assert all(len({fold[i] for i in c["ids"] if i in fold}) <= 1 for c in split["clusters"])
    data = {}
    own_data = {}
    for i in sorted(split["dev"]):
        im = tifffile.imread(R / rows[i]["image"]).astype(np.float32)
        if im.ndim == 3:
            im = im[..., 0]
        lo, hi = np.percentile(im, [1, 99])
        im = np.clip((im - lo) / max(hi - lo, 1e-6), 0, 1).astype(np.float32)
        slot = {key[i][s]: s for s in "ABCD"}
        ms = np.stack([tifffile.imread(R / rows[i]["label_" + slot[r]]) for r in ROLES]).astype(np.uint8)
        data[i] = (im, ms)
        # Load own 8 models (stored at half-res 512x768; upsample nearest to full-res im.shape so network sees identical pixel scale!)
        H, W = im.shape
        own_ms = []
        for rn in LRECIPES:
            m_h = np.load(REPO / f"data/_work/overnight/t1/lam/{i}__{rn}.npz")["label"].astype(np.uint8)
            m_full = np.repeat(np.repeat(m_h, 2, axis=0), 2, axis=1)[:H, :W]
            own_ms.append(m_full)
        own_data[i] = np.stack(own_ms).astype(np.uint8)  # (8, H, W)
    return data, own_data, seq, bits, fold


class Net(nn.Module):
    def __init__(self, cin):
        super().__init__()
        def blk(a, b, s=1, d=1):
            return nn.Sequential(nn.Conv2d(a, b, 3, s, d, dilation=d), nn.GroupNorm(8, b), nn.SiLU())
        self.f = nn.Sequential(
            blk(cin, 32), blk(32, 32), blk(32, 64, 2), blk(64, 64), blk(64, 96, 2), blk(96, 96),
            blk(96, 128, 2), blk(128, 128, d=2), blk(128, 128, d=2), nn.Dropout2d(0.1), nn.Conv2d(128, 1, 1),
        )

    def forward(self, x, w):
        y = self.f(x)
        w = F.adaptive_avg_pool2d(w, y.shape[-2:])
        return (y * w).flatten(1).sum(1) / w.flatten(1).sum(1).clamp_min(1e-6)


def feats(im, ms, mode):
    """im: H,W float (GPU); ms: M,H,W long (GPU) -> x: M,C,H,W and w: M,1,H,W"""
    M = ms.shape[0]
    oh = F.one_hot(ms, 5).permute(0, 3, 1, 2).float()
    b = torch.zeros_like(ms, dtype=torch.bool)
    b[:, :-1] |= ms[:, :-1] != ms[:, 1:]
    b[:, :, :-1] |= ms[:, :, :-1] != ms[:, :, 1:]
    w = F.max_pool2d(b[:, None].float(), 17, 1, 8)
    xs = [oh]
    if mode in ("img", "set"):
        xs.append(im[None, None].expand(M, 1, -1, -1))
    if mode == "set":
        xs.append((oh.sum(0, keepdim=True) - oh) / max(M - 1, 1))
        dis = (ms != ms[:1]).any(0)[None, None].float()
        w = torch.maximum(w, F.max_pool2d(dis, 17, 1, 8).expand(M, 1, -1, -1))
    return torch.cat(xs, 1), w


@torch.no_grad()
def score_masks(net, im_gpu, ms_gpu, mode):
    """Score M masks (M=4 or M=8) with horizontal flip TTA, chunked if M > 4 to save VRAM."""
    M = ms_gpu.shape[0]
    s = torch.zeros(M, device=dev)
    with torch.autocast("cuda", dtype=torch.bfloat16):
        for fl in (False, True):
            im_f = im_gpu.flip(-1) if fl else im_gpu
            ms_f = ms_gpu.flip(-1) if fl else ms_gpu
            x, w = feats(im_f, ms_f, mode)
            outs = []
            for start in range(0, M, 4):
                outs.append(net(x[start:start + 4].contiguous(memory_format=torch.channels_last), w[start:start + 4]).float())
            s = s + torch.cat(outs, 0)
    return (s / 2.0).cpu().numpy()


def run_mode(mode, data, own_data, seq, bits, fold, epochs=100):
    t0 = time.time()
    ids = sorted(data)
    cin = {"img": 6, "set": 11}[mode]
    CH, CW = 512, 768

    given_scores = {}
    own8_scores = {}
    own_draw_hits = {i: [] for i in ids}
    own_vs_all_hit = {}

    for k in range(5):
        tr = [i for i in ids if fold[i] != k]
        te = [i for i in ids if fold[i] == k]
        torch.manual_seed(k)
        rng = np.random.default_rng(k)
        net = Net(cin).to(dev).to(memory_format=torch.channels_last)
        opt = torch.optim.AdamW(net.parameters(), 2e-3, weight_decay=1e-2)
        steps = epochs * (len(tr) // 6 + 1)
        sched = torch.optim.lr_scheduler.OneCycleLR(opt, 2e-3, total_steps=steps)
        gpu_tr = {i: (torch.from_numpy(data[i][0]).to(dev), torch.from_numpy(data[i][1]).to(dev).long()) for i in tr}
        net.train()
        tf = time.time()
        for _ in range(steps):
            xs, ws, ys = [], [], []
            for i in rng.choice(tr, 6, replace=False):
                im, ms = gpu_tr[i]
                H, W = im.shape
                y0, x0 = rng.integers(0, H - CH + 1), rng.integers(0, W - CW + 1)
                im_c, ms_c = im[y0:y0 + CH, x0:x0 + CW], ms[:, y0:y0 + CH, x0:x0 + CW]
                if rng.random() < 0.5:
                    im_c, ms_c = im_c.flip(-1), ms_c.flip(-1)
                p = torch.from_numpy(rng.permutation(4)).to(dev)
                x, w = feats(im_c, ms_c[p], mode)
                xs.append(x); ws.append(w); ys.append(int((p == 0).nonzero()))
            with torch.autocast("cuda", dtype=torch.bfloat16):
                s = net(torch.cat(xs).contiguous(memory_format=torch.channels_last), torch.cat(ws))
            loss = F.cross_entropy(s.float().view(-1, 4), torch.tensor(ys, device=dev))
            opt.zero_grad(set_to_none=True); loss.backward(); opt.step(); sched.step()
        del gpu_tr
        net.eval()

        rng_eval = np.random.default_rng(100 + k)
        for i in te:
            im_g = torch.from_numpy(data[i][0]).to(dev)
            ms_g = torch.from_numpy(data[i][1]).to(dev).long()
            ms_o = torch.from_numpy(own_data[i]).to(dev).long()

            # (a) Given 4 masks
            sg = score_masks(net, im_g, ms_g, mode)
            given_scores[i] = sg

            # (b) Own 8 models ONLY (no proofread!)
            so = score_masks(net, im_g, ms_o, mode)
            own8_scores[i] = so

            # (c) Proofread + 3 random own models (10 draws/img)
            if mode == "img":
                # In img mode, each mask's score is completely independent of the pool!
                s_proof = sg[0]
                own_vs_all_hit[i] = int(s_proof > so.max())
                for _ in range(20):
                    idx3 = rng_eval.choice(8, 3, replace=False)
                    own_draw_hits[i].append(int(s_proof > so[idx3].max()))
            else:
                # In set mode, pool matters -> score proofread + 3 random own models (10 draws) and proofread + all 8
                s_all9 = score_masks(net, im_g, torch.cat([ms_g[:1], ms_o], 0), mode)
                own_vs_all_hit[i] = int(np.argmax(s_all9) == 0)
                for _ in range(10):
                    idx3 = rng_eval.choice(8, 3, replace=False)
                    pool4 = torch.cat([ms_g[:1], ms_o[idx3]], 0)
                    s4 = score_masks(net, im_g, pool4, mode)
                    own_draw_hits[i].append(int(np.argmax(s4) == 0))
            del im_g, ms_g, ms_o
        print(f"[{mode}] fold {k} done in {time.time() - tf:.1f}s (total {time.time() - t0:.1f}s)", flush=True)
        del net
        torch.cuda.empty_cache()

    # Metrics summary
    # (a) Given 4 masks: proofread top-1
    g_ok = np.array([int(np.argmax(given_scores[i]) == 0) for i in ids])
    g_seq = pd.DataFrame({"ok": g_ok, "seq": [seq[i] for i in ids]}).groupby("seq").ok.mean().mean()

    # (b) Own 8 models ONLY: Spot AUROC (fair OOF bad line), 2-mask pairwise acc, within-image Spearman
    rows_o = []
    for i in ids:
        truth = data[i][1][0]
        for idx_r, rn in enumerate(LRECIPES):
            acc = float((own_data[i][idx_r] == truth).mean())
            rows_o.append(dict(iid=i, seq=seq[i], fold=fold[i], recipe=rn, acc=acc, score=float(own8_scores[i][idx_r])))
    dfo = pd.DataFrame(rows_o)
    dfo.to_csv(OUT / f"judge100_{mode}_own8.csv", index=False)

    # Fair OOF bad-quarter cut
    fine = np.zeros(len(dfo), dtype=int)
    for f_ in range(5):
        cut = float(np.quantile(dfo[dfo.fold != f_].acc, 0.25))
        fine[dfo.fold == f_] = (dfo[dfo.fold == f_].acc >= cut).astype(int)
    own_auroc = float(roc_auc_score(fine, dfo.score))

    pair_hits = []
    sps = []
    for _, g in dfo.groupby("iid"):
        sc, tr_a = g.score.to_numpy(), g.acc.to_numpy()
        r = spearmanr(sc, tr_a).statistic
        if not np.isnan(r):
            sps.append(float(r))
        for a in range(len(sc)):
            for b in range(a + 1, len(sc)):
                if abs(tr_a[a] - tr_a[b]) < 1e-9:
                    continue
                pair_hits.append(float((sc[a] > sc[b]) == (tr_a[a] > tr_a[b])))
    own_pair = float(np.mean(pair_hits))
    own_sp = float(np.mean(sps))

    # (c) Proofread vs 3 random own models (and vs all 8)
    d4_img = np.array([np.mean(own_draw_hits[i]) for i in ids])
    d4_seq = pd.DataFrame({"ok": d4_img, "seq": [seq[i] for i in ids]}).groupby("seq").ok.mean().mean()
    d9_img = np.array([own_vs_all_hit[i] for i in ids])
    d9_seq = pd.DataFrame({"ok": d9_img, "seq": [seq[i] for i in ids]}).groupby("seq").ok.mean().mean()

    res = [
        f"## Mode `{mode}` (1 seed x 5 folds, {time.time() - t0:.0f}s)",
        f"- **Given 4 masks (repro sanity):** {100*g_ok.mean():.1f}% per image / {100*g_seq:.1f}% per sequence",
        f"- **Proofread vs 3 random OWN models (unseen architectures, chance 25%):** **{100*d4_img.mean():.1f}%** per image / **{100*d4_seq:.1f}%** per sequence",
        f"- **Proofread vs ALL 8 OWN models (9 masks, chance 11.1%):** **{100*d9_img.mean():.1f}%** per image / **{100*d9_seq:.1f}%** per sequence",
        f"- **OWN 8 models ONLY (NO proofread! 1,056 masks):** Fair OOF Spot AUROC = **{own_auroc:.3f}** | 2-mask Pairwise Acc = **{100*own_pair:.1f}%** | Within-img Spearman = **{own_sp:.3f}**",
        "",
    ]
    print("\n".join(res), flush=True)
    return res


def main():
    arg = sys.argv[1] if len(sys.argv) > 1 else "both"
    modes = ["img", "set"] if arg == "both" else [arg]
    t0 = time.time()
    data, own_data, seq, bits, fold = load()
    print(f"Loaded {len(data)} dev images + 8 own models each in {time.time() - t0:.1f}s", flush=True)
    lines = ["# Test #1: Does `judge100` generalize beyond `model_1–3` to our own 8 trained lamella models?", ""]
    for m in modes:
        lines += run_mode(m, data, own_data, seq, bits, fold, epochs=100)
    txt = "\n".join(lines) + "\n"
    (OUT / "report_judge100_own.md").write_text(txt)
    print("Wrote", OUT / "report_judge100_own.md")


if __name__ == "__main__":
    main()
