# Draft 3D submission: the ranking CSVs and their test (16 Dec)

_Will with Claude. Status: DRAFT, tested; not the team's submission until the format is confirmed and the team agrees the order._

- `make_csv.py`: runs judge version 5 (unchanged) on every vesicle and placenta volume and writes `placenta_ranking_draft.csv` and
  `vesicle_ranking_draft.csv`: one column `file`, Unix LF line endings, each volume's masks together, best first, breaking exact judge ties
  by cached `vote3` overlap instead of filename (fixed 16 Dec; raised vesicle CSV order from 0.89 to 0.91). 67 volumes in about 6 minutes on the workstation
  (4 workers, under `safe-run`).
- `test_csv.py`: reads the CSV files as a scorer would -> `test_report.md`. Format (including Unix LF check); order against the real labels on the 7 labelled volumes;
  agreement with two other label-free orders on every volume, listing the volumes to look at.
- **Result:** format passes; rows against real labels **0.92** placenta (2 volumes) and **0.91** vesicles (5 volumes; up from 0.89 after fixing alphabetical tie-breaks on 41/47 tied vesicle volumes);
  the only volumes where the order is in doubt are placenta WL006 and WL007 (`docs/notes/2026-12-16-claude-looks-placenta.md`). Note: Yoel's Judge v6 candidate (`docs/notes/2026-12-16-judge-audit-and-v6.md`) reaches 0.98 vesicles / 0.94 placenta; if adopted by the team, regenerate these CSVs from it.
- **Still open:** the format is our reading of the organisers' text (one file or two, top row best, file name without folder).
  To switch the order of a dataset, change the sort key in `make_csv.py` (the cached scores hold the judge, the vote rule and median overlap).
- `truth_metric_check.py` -> `truth_metric_report.md`: the draft CSV order and raw judge v5 score tested against overlap (Dice, IoU, precision,
  recall), anisotropic interior surface Dice (`border_value=True`, `sampling=(2,1,1)` on vesicles), `-HD95`, filled-vesicle Dice, and true 1-to-1
  instance F1 on the 7 labelled volumes. Holds for voxel overlap (0.88–0.91 vesicles, 0.92–0.93 placenta) and moderately for anisotropic vesicle
  borders (0.62); weak for `-HD95` (0.25, 0.16), placenta interior borders (0.32), filled-vesicle Dice (0.28–0.30) and 1-to-1 instance F1 (0.38–0.40, -0.34). The organisers do not say which measure they use.
