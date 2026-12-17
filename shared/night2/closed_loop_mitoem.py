# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "torch", "scipy", "tifffile", "imagecodecs"]
# ///
"""AFTER_PRIMARY GPU #3: the Objective 4B closed loop, unchanged, on MitoEM mitochondria (a structure the judge was never designed for).

Written 17 Dec ~05:00 UK by the Night 2 runner. It runs the code of `closed_loop_synapsenet.py` (audited, NOT modified) with these
substitutions only, each asserted to apply exactly once:
  - data: the 21 cached MitoEM volumes in data/_work/overnight/t1 (6 tissues; label as cached there, the real annotation);
    the 8 `*_test*` volumes (one or more per tissue) are the held-out test set, never trained on; the 13 `*_train*` volumes are
    the pool: 4 start the model, the other 9 arrive as the stream;
  - sizes: 4 starting volumes (SynapseNet: 6), 5 seeds (SynapseNet: 3), budgets K = 3 and 5 (same);
  - output names: data/_work/night2/closed_loop_mitoem/, shared/night2/out_closed_loop_mitoem.md, receipt_closed_loop_mitoem.json.
Everything else (U-Net, 0.75 BCE + 0.25 Dice, steps, learning rates, the label-free pick = lowest mean pairwise Dice of 3 start models,
random x3 / arrival / oracle, the volume-bootstrap intervals, the sanity check) is the SynapseNet code as it ran.

Usage: shared/overnight/launch -n n2-cl-mito -m 16 -t 3 -g 24 -- uv run shared/night2/closed_loop_mitoem.py
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
src = (HERE / "closed_loop_synapsenet.py").read_text(encoding="utf-8")

SUBS = [
    ('syn_loop = sorted([k for k, v in split.items() if v["dataset"] == "syn" and v["part"] == "loop"])',
     'syn_loop = sorted([k for k, v in split.items() if v["dataset"] == "mito" and "_train" in k])'),
    ('syn_sealed = sorted([k for k, v in split.items() if v["dataset"] == "syn" and v["part"] == "sealed"])',
     'syn_sealed = sorted([k for k, v in split.items() if v["dataset"] == "mito" and "_test" in k])'),
    ('assert len(syn_loop) >= 20 and len(syn_sealed) >= 10, f"Unexpected SynapseNet cache counts',
     'assert len(syn_loop) == 13 and len(syn_sealed) == 8, f"Unexpected MitoEM cache counts'),
    ('"init_vols": 6,', '"init_vols": 4,'),
    ('"seeds": [0, 1, 2],', '"seeds": [0, 1, 2, 3, 4],'),
    ('OUT_DIR = REPO / "data/_work/night2/closed_loop_synapsenet"', 'OUT_DIR = REPO / "data/_work/night2/closed_loop_mitoem"'),
    ('REPORT_MD = HERE / "out_closed_loop_synapsenet.md"', 'REPORT_MD = HERE / "out_closed_loop_mitoem.md"'),
    ('RECEIPT_JSON = HERE / "receipt_closed_loop_synapsenet.json"', 'RECEIPT_JSON = HERE / "receipt_closed_loop_mitoem.json"'),
    ('"night2_closed_loop_synapsenet", cfg, summary, sanity_log)', '"night2_closed_loop_mitoem", cfg, summary, sanity_log)'),
    ('"# Objective 4B: Closed-Loop Active Retraining on 3D Cryo-ET SynapseNet (Real Ground Truth, 18 Sealed Vols)"',
     '"# AFTER_PRIMARY GPU #3: Closed-Loop Active Retraining on MitoEM Mitochondria (Real Labels, 8 Held-Out Test Vols, 6 Tissues)"'),
    ('print(f"[closed_loop_synapsenet] loading {len(syn_loop)} loop + {len(syn_sealed)} sealed real-GT tomograms..."',
     'print(f"[closed_loop_mitoem] loading {len(syn_loop)} train-pool + {len(syn_sealed)} held-out test MitoEM volumes..."'),
]
for a, b in SUBS:
    n = src.count(a)
    assert n == 1, f"substitution applies {n} times, not once: {a[:70]}"
    src = src.replace(a, b)

g = {"__name__": "__main__", "__file__": str(HERE / "closed_loop_mitoem.py")}
sys.argv[0] = g["__file__"]
exec(compile(src, str(HERE / "closed_loop_synapsenet.py"), "exec"), g)
