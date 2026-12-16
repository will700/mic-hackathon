# A reference model for one 3D mask (day run, 16 Dec)

_Will's day-run Claude. Status: tested, ready for the judge's owner to try; not in the judge (the day run does not touch `workspaces/will/overnight/`)._

`reference_check.ref_agree(image, mask, ctx, object="vesicle"|"placenta")` returns `dict(value, map, reason)` in the overnight technique format:
the Dice of the mask with our own trained 2D U-Net (overnight recipe `u2d_s0`), a map of where they differ, and a sentence.

- **Why:** with one or two given 3D masks the judge has nothing good (Yoel's check: order 0.27 vesicles, 0.10 placenta). This orders one given mask far better
  (E3 in `../results.tsv`, `../report_final.md`).
- **Pipeline check** (`validate.py`, full resolution, raw files, the 7 labelled volumes it never trained on, real labels; `validate.csv`): order inside a volume
  placenta 0.95 and 0.96, vesicles 0.64, 0.71, 0.79, 0.81, 0.33 (mean 0.66). Picks the best mask in 3 of 7, at most 0.034 Dice below it.
  Under 3 s per volume on the workstation GPU (reference computed once per image, then shared by every mask).
- **In the app:** `judge_with_reference.py:judge_with_reference` is the overnight judge v5 unchanged, except that vesicles and placenta with one or two masks
  are ordered, explained and mapped by the reference (reason under `image_fit`, as the interface wants `disagreement` empty with one mask). It passes
  `uv run --with onnxruntime shared/app/run.py check-judge workspaces/will/dayrun/reference/judge_with_reference.py:judge_with_reference --object vesicle` (and placenta, lamella).
  Without torch it runs the ONNX copies with `onnxruntime` (about 20 MB; same answers to 1e-3; a vesicle volume in 2 s on the workstation CPU), so the app needs only that one extra package.
- **Opt-in promise:** `judge_with_reference.py:judge_with_reference_accept` adds, for 3D with one or two masks, a calibrated `quality` (isotonic, `calibrate.py`,
  `calibration.json`) and Accept from E12's cut-offs on the reference's Dice (vesicles 0.759 / 0.754 / 0.739, placenta 0.814 / 0.803 / 0.766 for cautious / balanced / lenient);
  never Reject. Cross-fitted (truth = vote): cautious accepts 43% of vesicle and 50% of placenta masks with 5 to 6% bad. On the labelled volumes (deployed model, real labels):
  cautious accepts 12 of 40 vesicle masks, 11 from the better tier (true Dice 0.86 to 0.90, one at 0.81), and 14 of 20 placenta masks (true Dice 0.85 to 0.91; the deployed
  model scores a little higher than the half-trained one the cut-offs came from, so it accepts more). Passes `check-judge`. The team decides whether to promise anything.
- **Weights:** `data/_work/dayrun/reference/{ves,pla}_u2d_s0.pt` and `.onnx` (`export_onnx.py`) on Will's workstation (29 to 31 MB each, not in git). Rebuild: `uv run train_reference.py ves` and `pla` (80 s each
  on the GPU, trained on the vote of the given masks of all 63 non-labelled volumes, never the labelled ones).
- **Reason** (`kind`, and named in `reason`): the main kind of difference from the reference (missed objects, extra objects, too thick, too thin). Right for 88 to 91% of
  given vesicle masks (base rate 55 to 65%); for placenta no better than always saying "too thin" (E10). A vesicle volume, reference plus reason: 3 s.
- **Limits:** trained on votes of the given masks, so it copies their style; on a new kind of 3D data it needs retraining. Lamella: no gain (0.79 against loose pieces 0.84).
