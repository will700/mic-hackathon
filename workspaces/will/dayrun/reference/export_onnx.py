# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "torch", "onnx", "onnxruntime", "onnxscript"]
# ///
"""Export the reference models to ONNX, so the app can run them with onnxruntime (about 20 MB) instead of torch (about 2 GB).

usage: uv run export_onnx.py      -> data/_work/dayrun/reference/{ves,pla}_u2d_s0.onnx, and checks onnxruntime against torch on random slices
"""
import os, sys
import numpy as np, torch

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "../../../.."))
sys.path.insert(0, os.path.join(REPO, "workspaces/will/overnight/track1"))
import train3d as T  # noqa: E402
import onnxruntime as ort  # noqa: E402

W = os.path.join(REPO, "data/_work/dayrun/reference")
for ds in ("ves", "pla"):
    ck = torch.load(f"{W}/{ds}_u2d_s0.pt", map_location="cpu", weights_only=False)
    net = T.UNet(2, ck["R"]["base"], [2, 2, 2, 2]); net.load_state_dict(ck["state"]); net.eval()
    x = torch.rand(2, 1, 256, 256)
    torch.onnx.export(net, x, f"{W}/{ds}_u2d_s0.onnx", input_names=["x"], output_names=["logit"], opset_version=17,
                      dynamic_axes={"x": {0: "n", 2: "h", 3: "w"}, "logit": {0: "n", 2: "h", 3: "w"}}, dynamo=False)
    s = ort.InferenceSession(f"{W}/{ds}_u2d_s0.onnx", providers=["CPUExecutionProvider"])
    for shape in [(3, 1, 512, 512), (1, 1, 256, 256), (2, 1, 448, 368)]:
        xi = np.random.default_rng(0).random(shape, dtype=np.float32)
        a = s.run(None, {"x": xi})[0]; b = net(torch.from_numpy(xi)).detach().numpy()
        print(ds, shape, "max |onnx - torch|", float(np.abs(a - b).max()), "same sign share", float(((a > 0) == (b > 0)).mean()))
    print(ds, "onnx size", os.path.getsize(f"{W}/{ds}_u2d_s0.onnx") // 1024 // 1024, "MB")
