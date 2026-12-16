# Extra results of the overnight run, in full (16 Dec)

_Moved here from the report at the top of `docs/notes/2026-12-15-overnight-plan.md`, which keeps one line each._

**Also found (M2, a lead):** one 3D mask shows whether a slice-by-slice or a full-3D method made it, on model families never seen in training
(SynapseNet 0.99, vesicles 0.81, placenta 0.72 right; chance 0.5), mostly from how much it jumps between slices. It could tell a model builder
"this looks slice-by-slice; its mistakes are of that kind". `workspaces/will/overnight/design/m2.py`. **But (M1) do not suggest a method from the
mask's main mistake:** that does worse than always suggesting the best method (vesicles -0.20 Dice, placenta -0.07, SynapseNet level), because the
method with the least of one kind of mistake is lopsided. `design/m1.py`.

**Repair, measured not built (Will's idea):** on 3D, a vote of all masks weighted by the judge's scores is never worse than the judge's
pick and sometimes better (Dice against the truth: placenta 0.85 against 0.81, SynapseNet 0.87 against 0.86, vesicles equal; the best single
mask, found with the truth, 0.92 / 0.87 / 0.86). A plain vote is unsafe when one model is broken (SynapseNet 0.82). Lamella was settled on
15 Dec: no repair feature. Suggest: an optional "combined mask" (score-weighted vote) for 3D, not region-by-region repair. `workspaces/will/overnight/repair.py`.

**The heavy yardstick (a small 3D CNN on the image and one mask, trained on our real model masks):** no better than the simple checks.
One mask, spot the worst quarter: vesicles 0.74 (simple 0.83 to 0.86), placenta 0.98 (0.99), SynapseNet 0.94 (0.87 plain average, 0.95 recipe).
Staying simple costs nothing we can measure. `workspaces/will/overnight/neural_yard.py`, `design/neural_compare.py`.

**Track 4, with the real judge and one mask:** image changes barely move its quality (rank correlation with the original 0.93 to 1.00 for noise,
blur, low contrast, brightness; 0.85 for blur on vesicles). A good-looking mask in the wrong place is caught: shifted by 8% of the width,
AUROC 0.94 (lamella) and 0.75 (vesicles); taken from another image, 0.91 and 0.90. `workspaces/will/overnight/track4.py`.

**A second outside dataset, a structure we never designed for (MitoEM 2.0: mitochondria in FIB-SEM, 21 volumes of 6 tissues, real labels;
our models trained on 3 tissues and run on the other 3, Dice 0.04 to 0.90):** harder. The one-mask recipe chosen on our three datasets, applied
unchanged, spots the worst quarter at 0.79 (0.80 with other masks); the plain one-mask average 0.76, barely above the image-only control
(0.75), because whole tissues fail together. Recipes tuned on MitoEM itself reach 0.85 to 0.88, and agreement is weaker when every model fails
on an unseen tissue in the same places. Reasons from the vote still beat the baseline (69% against 60%). **So: on a new structure, expect about
0.8, and tune on a few labelled volumes if you have them.** `workspaces/will/overnight/design/out/compare_mito.md`, `d8_mito.md`.

