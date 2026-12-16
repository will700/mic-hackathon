# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "torch", "tifffile", "scipy", "onnx", "onnxruntime", "onnxscript"]
# ///
"""Train the lamella reference for the app: the overnight recipe l_s0 (2D U-Net, 5 classes) on the corrected masks of all 132 dev images, with saved
weights and an ONNX copy. Never reads the holdout (the sweep cache holds dev images only).

usage (repo root): uv run workspaces/will/dayrun/reference/train_lamella.py    -> data/_work/dayrun/reference/lam_l_s0.{pt,onnx}
Evidence that such a reference is useful for ONE given lamella mask: its map finds 80% of the mask's wrong pixels in 10% of the image (judge's self-fit
map 72%; E6c). For ordering or spotting it is not better than loose pieces (0.79 against 0.84), so use it for the map.
Training loop, sampling and network imported unchanged from workspaces/will/overnight/track1/trainlam.py.
"""
import os, sys, time
import numpy as np, torch, torch.nn.functional as F

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "../../../.."))
sys.path.insert(0, os.path.join(REPO, "workspaces/will/overnight/track1"))
import trainlam as L  # noqa: E402
from train3d import UNet  # noqa: E402

W = os.path.join(REPO, "data/_work/dayrun/reference")
if __name__ == "__main__":
    D = L.load_all(); R = L.RECIPES["l_s0"]; items = list(D.values())
    torch.manual_seed(R["seed"]); rng = np.random.default_rng(R["seed"])
    net = UNet(2, R["base"], [2, 2, 2, 2]).to(L.dev); net.out = torch.nn.Conv2d(R["base"], 5, 1).to(L.dev)
    opt = torch.optim.AdamW(net.parameters(), 1e-3, weight_decay=1e-4); sch = torch.optim.lr_scheduler.OneCycleLR(opt, 2e-3, total_steps=R["iters"]); t0 = time.time()
    for it in range(R["iters"]):
        x, y = L.batch(items, rng, R)
        with torch.autocast("cuda", torch.bfloat16):
            lo = F.cross_entropy(net(x).float(), y)
        opt.zero_grad(); lo.backward(); opt.step(); sch.step()
    print(f"trained on {len(items)} dev images, {time.time() - t0:.0f}s", flush=True)
    net = net.float().cpu().eval(); os.makedirs(W, exist_ok=True)
    torch.save(dict(state=net.state_dict(), recipe="l_s0", R=R, classes=5, trained_on=sorted(D)), f"{W}/lam_l_s0.pt")
    torch.onnx.export(net, torch.rand(1, 1, 512, 768), f"{W}/lam_l_s0.onnx", input_names=["x"], output_names=["logit"], opset_version=17,
                      dynamic_axes={"x": {0: "n", 2: "h", 3: "w"}, "logit": {0: "n", 2: "h", 3: "w"}}, dynamo=False)
    import onnxruntime as ort
    s = ort.InferenceSession(f"{W}/lam_l_s0.onnx", providers=["CPUExecutionProvider"]); xi = np.random.default_rng(0).random((1, 1, 512, 768), dtype=np.float32)
    a = s.run(None, {"x": xi})[0].argmax(1); b = net(torch.from_numpy(xi)).detach().numpy().argmax(1); print("onnx = torch on", f"{(a == b).mean():.5f}", "of pixels")
