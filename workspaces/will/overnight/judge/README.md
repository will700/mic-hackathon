# The overnight judge: the recommended design, ready for the app (version 5, 16 Dec ~09:10)

**Version 5 follows Yoel's checks on the masks we were GIVEN** (`workspaces/yoel/given-masks/README.md`, `workspaces/yoel/pillar-combos/given_models_check.py`).
Rerun of his scripts, unchanged, with version 5 (`checks/`):

| | Before (version 4) | Version 5 |
|---|---|---|
| Lamella, 4 given masks: puts the corrected mask first (luck 25%) | 32% per image | **59%** per image, **50%** per sequence (= `energy_l1`, 61% / 50%) |
| Vesicles, all given masks: order against true quality (5 volumes) | 0.72 | **0.89** (plain agreement) |
| Placenta, all given masks (2 volumes) | 0.93 | **0.93** (WL011 0.89, WL019 0.96; picks the best in WL019) |
| Wrong Rejects of single 3D masks (placenta) | 19 of 20 | **0** (one or two masks always go to Review) |

- **Lamella, 3 or more masks:** order by image fit with a short border (`energy_l1`); quality = agreement among the masks, calibrated on the 3 given
  models of the 132 dev images (`calib_lamella.py` -> `params_lamella.json`). Cross-fitted over 5 dev folds: balanced accepts 68% of given masks with
  5.9% bad (cautious 4.1%, lenient 8.4%); its rejects are 87% truly bad.
- **3D, 3 or more masks:** order by agreement, the best single check on our loop volumes (vesicles: median overlap; placenta: image-weighted vote).
  No quality number (ours did not carry over to the given masks), so every verdict is Review.
- **Any object, 1 or 2 masks:** order by the average of the one-mask checks (`params.json`, `make_judge.py`); no quality, so Review only.
- **Honesty note:** the 7 labelled 3D volumes have now been scored more than once (Yoel's check, then twice by version 5). The placenta check was
  switched back to the loop's choice after the first rerun showed plain agreement doing worse there. Treat the 3D numbers above as a check, not a test.

Check: `uvx --from shared/app maskcheck check-judge workspaces/will/overnight/judge/overnight_judge.py:overnight_judge [--object vesicle]` (passes for all three).
Use: `maskcheck run FOLDER --object lamella --judge workspaces/will/overnight/judge/overnight_judge.py:overnight_judge`. Marked as a placeholder until the team agrees.
