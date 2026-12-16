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
  Without torch it runs the ONNX copies with `onnxruntime` (about 20 MB; same answers to 1e-3), so the app needs only that one extra package. CPU times (8 threads):
  a vesicle volume 2 s; a full 512^3 placenta volume 19 s for the first mask (the reference), 4 s for each further mask, 5.7 GB peak memory.
- **Lamella** (`object="lamella"`, weights `lam_l_s0.{pt,onnx}` from `train_lamella.py`: overnight recipe l_s0 on the corrected masks of all 132 dev images, 2 min on the GPU):
  use it for the MAP only. Its map finds 80% of a given model mask's wrong pixels in 10% of the image (the judge's self-fit map 72%, E6c, from fold models that never saw
  the image); for ordering one lamella mask loose pieces stays better (0.84 against 0.79). `judge_with_reference` keeps v5's lamella order and takes only the map and the
  image-fit reason from it (e.g. "Vacuum where the reference sees Lamella"). Full-resolution pipeline check on img_0034 (in-sample, so optimistic): 60 to 94% of each
  given model mask's wrong pixels inside a map covering 0.8 to 5.5% of the image.
- **Lamella, 3+ masks: Fred's one-piece rule first (E24, 15:25):** masks whose lamella has more than 0.1% outside its biggest piece go after the others (unless all break it), then v5's image fit; the verdict is taken for the new first mask with v5's limits. Corrected mask first 65.9% per image, 55.8% per sequence (v5 59.1%, 50.1%), never worse at any of 20 seeds; Accept unchanged. `../e24/`.
- **Vesicle order with a thickness penalty (E25, 14:15):** for vesicles `ref_agree` also returns `order_value` = Dice minus 0.05 x the share by which extra voxels outnumber missing ones against the reference; `judge_with_reference` orders by it. Vote: order 0.725 to 0.753 (+0.028, +0.008 to +0.050); real labels, looked at once: 0.61 to 0.71. `value` stays the plain Dice, which the Accept cut-offs use. Placenta unchanged (no gain). `../e25/report_e25.md`.
- **Opt-in promise, three or more 3D masks (E19, added 13:25 at Yoel's request):** `judge_with_reference_accept` keeps v5's order and accepts the top mask when its median
  Dice with the others reaches the lowest top agreement seen on the given masks (vesicles 0.748, placenta 0.792, at half size), else Review; quality = isotonic chance from
  each mask's agreement (`calibration_loop.json`, `../e19/calibrate_several.py`). The agreement top was never in the worst quarter with all given masks (0 of 58 volumes, vote;
  7 of 7 good on real labels). A labelled vesicle volume with its 8 masks: accepted end to end in `maskcheck run`.
- **Opt-in promise:** `judge_with_reference.py:judge_with_reference_accept` adds, for 3D with one or two masks, a calibrated `quality` (isotonic, `calibrate.py`,
  `calibration_loop.json`, from `../e17/recalibrate.py`) and Accept from cut-offs on the loop-trained reference's Dice set on sealed volumes (vesicles 0.762 / 0.758 / 0.751, placenta 0.823 / 0.819 / 0.799 for cautious / balanced / lenient);
  never Reject. Cross-fitted (truth = vote): cautious accepts 43% of vesicle and 50% of placenta masks with 5 to 6% bad. On the labelled volumes (deployed model, real labels):
  cautious accepts 12 of 40 vesicle masks, 11 from the better tier (true Dice 0.86 to 0.90, one at 0.81), and 14 of 20 placenta masks (true Dice 0.85 to 0.91; the deployed
  model scores a little higher than the half-trained one the cut-offs came from, so it accepts more). Passes `check-judge`. The team decides whether to promise anything.
- **New data, no labels: `train_own.py FOLDER NAME`.** Give it a folder in the app's layout with a few volumes that have 3 or more masks; it trains a reference on their
  per-voxel majority (about 60 s) and writes `NAME_u2d_s0.{pt,onnx}`; then `ref_agree(..., object=NAME)`. From only 2 vesicle volumes it ordered single given masks on the
  labelled volumes at 0.44 (our full reference 0.66, judge v5 0.27); on SynapseNet, 2 volumes spotted bad masks at 0.91 (E9b). `own_eval.py` repeats the test.
- **Weights:** `data/_work/dayrun/reference/{ves,pla}_u2d_s0.pt` and `.onnx` (`export_onnx.py`) on Will's workstation (29 to 31 MB each, not in git). Rebuild: `uv run train_reference.py ves` and `pla` (80 s each
  on the GPU, trained on the vote of the given masks of all 63 non-labelled volumes, never the labelled ones).
- **Reason** (`kind`, and named in `reason`): the main kind of difference from the reference (missed objects, extra objects, too thick, too thin). Right for 88 to 91% of
  given vesicle masks (base rate 55 to 65%); for placenta no better than always saying "too thin" (E10). A vesicle volume, reference plus reason: 3 s.
- **Cautions (independent audit, 16 Dec 11:25):** placenta ordering is not proven better than "the bigger mask is better" (E16: 0.70 vs 0.81 by vote, +0.10, -0.13 to
  +0.30); vesicles clearly are (size -0.08). Never score the deployed weights on their own training data (3D loop and sealed volumes, lamella dev images): in-sample.
  Fixed (E17): the opt-in Accept judge now uses a reference trained on loop volumes only, with cut-offs set on the sealed volumes it never saw (`calibration_loop.json`).
- **Limits:** trained on votes of the given masks, so it copies their style; on a new kind of 3D data it needs retraining. Lamella: no gain (0.79 against loose pieces 0.84).
