# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "torch", "tifffile", "scipy", "onnx", "onnxscript"]
# ///
"""Train the learned pick for use in the judge: the 'set' network of learned_pick.py on ALL 132 dev images (never the holdout), one network per seed,
saved as ONNX (the convolutions only; judge_learned.py builds the inputs and averages the output over the judged region, as learned_pick.py does).
usage (repo root): uv run workspaces/will/judge100/train_final.py [SEEDS] [EPOCHS]   -> data/_work/judge100/weights/pick_set_s{seed}.onnx"""
import os, sys, time
_a = sys.argv[1:]; sys.argv = [sys.argv[0], "set"] + _a
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import torch  # noqa: E402
import learned_pick as LP  # noqa: E402

if __name__ == "__main__":
    W = os.path.join(LP.OUT, "weights"); os.makedirs(W, exist_ok=True); t0 = time.time(); data, seq, bits, fold = LP.load(); ids = sorted(data)
    for seed in range(LP.SEED0, LP.SEED0 + LP.SEEDS):
        net = LP.run_fold(data, ids, [], 1000 + seed, return_net=True).float().eval().to(memory_format=torch.contiguous_format)
        torch.save(net.state_dict(), f"{W}/pick_set_s{seed}.pt")
        torch.onnx.export(net.f.cpu(), torch.zeros(1, 11, 64, 96), f"{W}/pick_set_s{seed}.onnx", input_names=["x"], output_names=["y"],
                          dynamic_axes={"x": {0: "n", 2: "h", 3: "w"}, "y": {0: "n", 2: "h8", 3: "w8"}}, opset_version=17, dynamo=False)
        print(f"seed {seed} saved {time.time() - t0:.0f}s", flush=True)
