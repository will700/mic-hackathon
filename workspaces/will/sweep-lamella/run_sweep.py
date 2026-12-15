# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "tifffile", "imagecodecs", "scikit-learn", "joblib"]
# ///
"""Run every signal in signals.py on the 117 dev lamella images; write results.json and print a table.
Usage: uv run run_sweep.py [signal ...]"""
import json, sys, time
import numpy as np
from joblib import Parallel, delayed
import harness as h, signals as S

# layout model: class transitions pooled over all candidates of the other dev folds (no key)
def trans_counts(i):
    d = h.load(i); v = np.zeros((5, 5)); hz = np.zeros((5, 5))
    for a in range(4):
        tv, th = S.transitions(d["L"][:, a].reshape(512, 768))
        np.add.at(v, (tv[:, 0], tv[:, 1]), 1); np.add.at(hz, (th[:, 0], th[:, 1]), 1)
    return d["fold"], v, hz
TC = Parallel(64)(delayed(trans_counts)(i) for i in h.DEV)
T = {}
for f in range(5):
    v = sum(c[1] for c in TC if c[0] != f) + 1; hz = sum(c[2] for c in TC if c[0] != f) + 1
    T[f] = {"v": np.log(v / v.sum()), "h": np.log(hz / hz.sum())}
S.set_transition_model(T)

names = sys.argv[1:] or list(S.SIGNALS)
def run_one(i):
    S.set_transition_model(T)  # workers re-import signals.py, so hand them the model
    d = h.load(i); out = {}
    for n in names:
        try: out[n] = [float(x) for x in S.SIGNALS[n](d)]
        except Exception as e: out[n] = None; print(n, i, e, file=sys.stderr)
    return i, out
t = time.time()
R = dict(Parallel(40)(delayed(run_one)(i) for i in h.DEV))
print(f"ran {len(names)} signals on {len(R)} dev images in {time.time() - t:.0f}s")
res = json.load(open("results.json")) if __import__("os").path.exists("results.json") else {}
for n in names:
    sc = {i: R[i][n] for i in R if R[i][n] is not None}
    m = h.evaluate(sc); m["family"] = S.FAMILY[n]; res[n] = m
json.dump(res, open("results.json", "w"), indent=1)
json.dump({n: {i: R[i][n] for i in R} for n in names} | (json.load(open("scores.json")) if __import__("os").path.exists("scores.json") and sys.argv[1:] else {}), open("scores.json", "w"))
print(f"{'signal':28s} {'family':10s} top1   rank  rho    folds")
for n, m in sorted(res.items(), key=lambda kv: -kv[1]["top1"]):
    print(f"{n:28s} {m['family']:10s} {m['top1']:.1%} {m['mean_rank']:.2f} {m['rho']:+.2f}  8b {m['top1_8bit']:.0%} 16b {m['top1_16bit']:.0%}  " + " ".join(f"{x:.0%}" for x in m["folds"]))
