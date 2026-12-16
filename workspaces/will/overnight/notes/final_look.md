# The one final look: sealed and labelled volumes (16 Dec, 03:00 UK)

_Shortlist frozen and pushed first (commit 09bcb1e, "Frozen before the one final look" in the overnight plan). Tables written with `FINAL=1`.
Numbers: `../design/out/compare_sealed.md`, `compare_labelled.md`, `compare_outside_sealed.md` (rebuild: `DESIGN_DIR=... uv run compare.py --part sealed|labelled`).
The lamella holdout stayed shut._

| Part | Spot, one mask (AUROC worst quarter) | Spot, several masks | Pick, several (quality lost) | Reasons from the vote (vs commonest kind) |
|---|---|---|---|---|
| Loop, for comparison (3 datasets) | by_job 0.91, flat 0.90, pillars 0.89 | by_job 0.955, one_check 0.94, pillars 0.93 | one_check level with best | 79 / 77 / 83% vs 68 / 48 / 67% |
| Sealed 3D (14 vesicle + 5 placenta volumes, truth = vote) | flat 0.91, pillars 0.92, by_job 0.89, one_check 0.86 (all level; control 0.75) | by_job 0.956, flat 0.958, pillars 0.961, one_check 0.94 | by_job 0.0035, one_check 0.0055 | 82 / 64% vs 36 / 43% |
| Labelled 3D (5 vesicle + 2 placenta volumes, **real labels**) | one_check 0.88; by_job 0.62 (vesicles 0.88, **placenta 0.35**); flat 0.62 | **one_check (agreement) 0.98**; by_job 0.93; flat 0.82 | one_check 0.005, by_job 0.019 | 79 / 100% vs 64 / 100% |
| SynapseNet sealed (18 volumes, real labels, another microscope) | flat 0.92, pillars 0.92, by_job 0.86 | one_check 0.98, flat 0.98, by_job 0.956 | one_check 0.004, by_job 0.008 | 86% vs 75% |

**Reading.**
- **The gain of the 2-to-3-check recipe (`by_job`) over simpler designs disappears on held-back data.** With several masks, a single
  agreement check is as good or better everywhere (0.94 to 0.98). With one mask, the plain average of all one-mask checks (`flat`) is level
  with or better than the recipe.
- **Placenta with one mask fails on the real labels** (2 volumes, about 5 bad masks: very few, but every design is below 0.65 there). The
  placenta one-mask checks were chosen against the vote, which is wrong in the same places as the masks. Do not promise anything for one placenta mask.
- **Pillars are still not needed:** they tie `flat` on held-back data, and on the loop they beat random groupings in 0 of 15 cells.
- **Reasons from the vote hold** on every held-back part.
- **Action taken (the plan's rule: "if the gain disappears there, go back to the simpler version"):** the judge now uses the simple recipe:
  one mask, the average of all one-mask checks; several masks, the single best check on the loop (agreement on 3D, loose pieces on lamella).
  `judge/params.json` version `overnight-3-simple`; `RECIPE=by_job uv run judge/make_judge.py` rebuilds the earlier one. No other choice was
  changed after the look.
