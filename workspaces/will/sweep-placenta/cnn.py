# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "torch"]
# ///
"""Noisy-label CNN signal (GPU). Per case and candidate set, train a small 3D CNN from the image to a RANDOM
member of the set per patch (so it learns what all candidates have in common that the image can explain), then
score each mask by soft Dice with, and by agreement on disputed voxels with, the CNN's probability map.
Damage that the image cannot explain (blocks, discs, slabs, speckle) should not be reproduced by the CNN.

Groups: real, indep, paired (each trained on its own set); pertype masks are scored with the indep map.
Output: OUT/cnn/{case}.jsonl rows keyed by (case, group, id) like signals.py.
"""
import json
import sys
import time

import numpy as np
import torch
import torch.nn as nn

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from common import CACHE, CASES, OUT, load

dev = "cuda"
torch.backends.cudnn.benchmark = True


def net():
    c = 32
    L = [nn.Conv3d(1, c, 3, padding=1), nn.GroupNorm(8, c), nn.GELU()]
    for d in (1, 2, 4, 8, 1):
        L += [nn.Conv3d(c, c, 3, padding=d, dilation=d), nn.GroupNorm(8, c), nn.GELU()]
    L += [nn.Conv3d(c, 1, 1)]
    return nn.Sequential(*L)


def train_map(img_t, S_t, steps=600, P=64, B=8, seed=0):
    g = torch.Generator(device="cpu").manual_seed(seed)
    torch.manual_seed(seed)
    model = net().to(dev)
    opt = torch.optim.AdamW(model.parameters(), 2e-3, weight_decay=1e-4)
    k = S_t.shape[0]
    n = img_t.shape[-1]
    for it in range(steps):
        xs, ys = [], []
        for _ in range(B):
            o = torch.randint(0, n - P, (3,), generator=g)
            j = int(torch.randint(0, k, (1,), generator=g))
            sl = (slice(o[0], o[0] + P), slice(o[1], o[1] + P), slice(o[2], o[2] + P))
            x = img_t[sl]
            y = S_t[j][sl]
            if torch.rand(1, generator=g) < 0.5:
                x, y = x.flip(0), y.flip(0)
            xs.append(x); ys.append(y)
        x = torch.stack(xs)[:, None]; y = torch.stack(ys)[:, None].float()
        with torch.autocast("cuda", dtype=torch.bfloat16):
            loss = nn.functional.binary_cross_entropy_with_logits(model(x).float(), y)
        opt.zero_grad(); loss.backward(); opt.step()
    model.eval()
    with torch.no_grad(), torch.autocast("cuda", dtype=torch.bfloat16):
        p = torch.sigmoid(model(img_t[None, None]).float())[0, 0]
    return p, loss.item()


def scores(m, p, disputed):
    m = m.float()
    sd = float(2 * (m * p).sum() / (m.sum() + p.sum() + 1e-6))
    pd = p[disputed]; md = m[disputed]
    agr = float((md * pd + (1 - md) * (1 - pd)).mean()) if disputed.any() else float("nan")
    return {"cnn_softdice": sd, "cnn_disputed": agr}


def main(cases):
    (OUT / "cnn").mkdir(parents=True, exist_ok=True)
    for case in cases:
        out = OUT / "cnn" / f"{case}.jsonl"
        if out.exists():
            continue
        t = time.time()
        while not (CACHE / f"{case}_syn.json").exists():
            time.sleep(10)
        img, R = load(case)
        img_t = torch.from_numpy((img - img.mean()) / img.std()).to(dev)
        syn = np.load(CACHE / f"{case}_syn.npz")
        unpack = lambda a: torch.from_numpy(np.unpackbits(a, axis=-1)[..., :256].astype(bool)).to(dev)
        rows = []
        sets = {"real": torch.from_numpy(R).to(dev), "indep": unpack(syn["indep"]), "paired": unpack(syn["paired"])}
        for gname, S in sets.items():
            p, loss = train_map(img_t, S, seed=int(case[2:]))
            vote = S.sum(0)
            disputed = (vote > 0) & (vote < len(S))
            pref = "c" if gname == "real" else "s"
            for i in range(len(S)):
                rows.append({"case": case, "group": gname, "id": f"{pref}{i}", **scores(S[i], p, disputed)})
            if gname == "indep":
                P = unpack(syn["pertype"])
                pt = unpack(syn["pt"])
                X = torch.cat([pt[None], P])
                for j in range(len(X)):
                    rows.append({"case": case, "group": "pertype", "id": f"p{j}", **scores(X[j], p, disputed)})
                del P, X
            np.save(CACHE / f"{case}_cnn_{gname}.npy", p.half().cpu().numpy())
        out.write_text("\n".join(json.dumps(r) for r in rows))
        print(case, f"{time.time() - t:.0f}s final loss {loss:.3f}", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:] or CASES)
