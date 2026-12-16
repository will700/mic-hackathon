# The overnight judge (16 Dec): the recommended design, ready for the app

- `overnight_judge.py`: the judge in the app's format (`shared/app/mask_inbox/docs/writing-a-judge.md`). It imports `../techniques.py`.
  Check: `uvx --from shared/app maskcheck check-judge workspaces/will/overnight/judge/overnight_judge.py:overnight_judge [--object vesicle]` (passes for all three objects).
  Use: `maskcheck run FOLDER --object lamella --judge workspaces/will/overnight/judge/overnight_judge.py:overnight_judge`.
- `params.json`: the frozen recipes, made by `make_judge.py` from `../design/` (loop masks only). For each object and situation (1 or 2 masks;
  3 masks; 4 or more): 1 to 3 label-free checks with direction, centre and scale; a calibration to "chance the mask is fine" (not in the
  worst quarter of our masks); accept cut-offs per mode from conformal risk control counted per sequence or volume (at most 5 / 10 / 20% bad
  among accepted on our data); reject where 80% of our masks were bad (capped below the lenient accept, so the modes agree).
- **Limits:** calibrated on our own masks (3 given lamella models plus our fold models; our 3D models scored against the vote). Placenta has
  11 volumes, so cautious mode never accepts there. Fitted on all loop data: the honest, cross-fitted numbers are in `../design/verdict.py`.
  Not yet checked on the sealed volumes or the labelled 3D volumes (the one final look comes at the end of the night).
