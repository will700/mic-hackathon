# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["numpy", "torch", "tifffile", "imagecodecs", "scipy", "onnx", "onnxscript"]
# ///
"""Five lamella reference models, so that one mask can be measured fairly: the shipped file (lam_l_s0.onnx) learned from the corrected masks of all 132
dev images, so a test on those images flatters it. Here each model learns from four folds of milling sequences and is used on the fifth.
Recipe, network and sampling are Will's, imported unchanged (workspaces/will/overnight/track1/trainlam.py, recipe l_s0). Never reads the holdout.

    uv run workspaces/yoel/one-mask/train_folds.py [FOLDS] [STEPS]      writes data/_work/one-mask/foldN/lam_l_s0.onnx"""
import csv, json, pathlib, sys, time
import numpy as np, tifffile, torch, torch.nn.functional as F
R = pathlib.Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R / "workspaces/will/overnight/track1"))
import trainlam as L
from train3d import UNet
L.dev = dev = "cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu"
which = [int(x) for x in (sys.argv[1] if len(sys.argv) > 1 else "01234")]; recipe = L.RECIPES["l_s0"]; steps = int(sys.argv[2]) if len(sys.argv) > 2 else recipe["iters"]
d = next(p.parent for p in (R / "data/fibsem").resolve().rglob("key.csv") if "__MACOSX" not in p.parts)
who = {r["image_id"]: r for r in csv.DictReader(open(d / "key.csv"))}; D = {}
for r in csv.DictReader(open(d / "data.csv")):
    id = r["image_id"]
    if id in L.FOLD:
        assert id not in L.SPLIT["holdout"]
        a = tifffile.imread(d / r["image"]).astype(np.float32); lo, hi = np.percentile(a, [1, 99]); a = np.clip((a - lo) / (hi - lo + 1e-9), 0, 1)  # as reference() in the app's judge/models.py
        h, w = a.shape[0] // 2, a.shape[1] // 2; t = tifffile.imread(d / r[f"label_{next(s for s in 'ABCD' if who[id][s] == 'proofread')}"])
        D[id] = a[:2 * h, :2 * w].reshape(h, 2, w, 2).mean((1, 3)).astype(np.float32), t[:2 * h:2, :2 * w:2].astype(np.int64), 8
print(len(D), "dev images on", dev, flush=True)
for f in which:
    train = [D[i] for i in D if L.FOLD[i] != f]; torch.manual_seed(recipe["seed"]); rng = np.random.default_rng(recipe["seed"] * 100 + f); t0 = time.time()
    net = UNet(2, recipe["base"], [2, 2, 2, 2]).to(dev); net.out = torch.nn.Conv2d(recipe["base"], 5, 1).to(dev)
    opt = torch.optim.AdamW(net.parameters(), 1e-3, weight_decay=1e-4); sch = torch.optim.lr_scheduler.OneCycleLR(opt, 2e-3, total_steps=steps)
    for it in range(steps):
        x, y = L.batch(train, rng, recipe); loss = F.cross_entropy(net(x).float(), y); opt.zero_grad(); loss.backward(); opt.step(); sch.step()
        if it % 100 == 99: print(f"fold {f} step {it + 1}: loss {loss.item():.4f}, {time.time() - t0:.0f} s", flush=True)
    net = net.cpu().eval(); to = R / f"data/_work/one-mask/fold{f}"; to.mkdir(parents=True, exist_ok=True); n = []
    with torch.no_grad():
        for i in D:
            if L.FOLD[i] == f: n.append(float((net(torch.from_numpy(np.ascontiguousarray(D[i][0]))[None, None]).argmax(1)[0].numpy() == D[i][1]).mean()))
    torch.onnx.export(net, torch.rand(1, 1, 512, 768), str(to / "lam_l_s0.onnx"), input_names=["x"], output_names=["logit"], opset_version=17, dynamic_axes={"x": {0: "n", 2: "h", 3: "w"}, "logit": {0: "n", 2: "h", 3: "w"}}, dynamo=False)
    print(f"fold {f}: {len(train)} images, {time.time() - t0:.0f} s, {100 * np.mean(n):.2f}% of the pixels right on {len(n)} images it never saw", flush=True)
