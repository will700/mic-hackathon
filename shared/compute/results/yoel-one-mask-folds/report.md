# yoel-one-mask-folds: the error map of one lamella mask in judge v6, with fold models

16 Dec 2026, Will's agent for Yoel (agent K). Source: the run of `shared/compute/requests/yoel-one-mask-folds.req` on Will's workstation
(20:35 to 20:46 UTC, exit 0, commit `43dc01cc`). Status: finished; the table is the output of `workspaces/yoel/one-mask/report.py`, not edited.

With a reference model that never saw the image's milling sequence, about a fifth of what the map marks red is really wrong, and the red
covers about three fifths of the wrong pixels.

- **What ran:** `train_folds.py` (five models by the recipe `l_s0`, one per fold of `shared/splits/lamella_split.json`), then
  `measure.py lamella folds v6`: each of the 3 given model masks of the 132 dev images goes through the app alone, with the model of the
  fold that did not train on its milling sequence. 396 masks. No holdout image.
- **The fold models on the images they never saw:** 95.44%, 98.84%, 98.56%, 97.41% and 98.88% of the pixels right (folds 0 to 4).
- **Judge code:** the commit is from before the v6 fix `24a9909`, but that fix did not change the path measured here (`_few_lamella` with a
  model, `_reference_probs`); it changed only the branch without a model. Checked by reading the diff, not by a second run.

| Object, files, judge | Masks | Red, of the image | Red, of what the mask marks | Wrong, of the image | Really wrong, of the red | Red, of what is wrong | Real mistakes among the first 3 places | Masks with one among them | Places |
|---|---|---|---|---|---|---|---|---|---|
| lamella-folds-v6 | 396 | 2.6% (1.8 to 3.4) | 3.3% (2.3 to 4.4) | 0.5% (0.4 to 0.6) | 19% (16 to 22) | 62% (59 to 65) | 15% (11 to 20) | 32% (24 to 41) | 24 (24 to 24) |

Intervals: 95%, by drawing milling sequences again (the script's own).

By how much of the thing is red: masks, really wrong of the red, real mistakes among the first 3 places

- to 2%: 259, 22%, 22%
- 2 to 5%: 80, 21%, 23%
- 5 to 10%: 35, 14%, 10%
- 10 to 20%: 18, 21%, 17%
- 20 to 30%: 1, 16%, 0%
- 30 to 50%: 3, 1%, 0%

**Not in this run:** the same table for `shipped` or `none`, so this file does not say how the fair number compares with the shipped model.

**Files that stay on the workstation** (Will's yes is needed before any leaves it): `data/_work/one-mask/csv/lamella-folds-v6.csv` (88 KB, one
row per mask), the run log (9 KB), and the five fold models `data/_work/one-mask/fold0` to `fold4` (`lam_l_s0.onnx`, 30 MB each).
Peak memory 3.2 GB of the 24 GB cap; 1 h 59 min of CPU time.
