# Draft 3D submission: the ranking CSVs and their test (16 Dec)

_Will with Claude. Status: DRAFT, tested; not the team's submission until the format is confirmed and the team agrees the order._

- `make_csv.py`: runs judge version 5 (unchanged) on every vesicle and placenta volume and writes `placenta_ranking_draft.csv` and
  `vesicle_ranking_draft.csv`: one column `file`, each volume's masks together, best first. 67 volumes in about 6 minutes on the workstation
  (4 workers, under `safe-run`).
- `test_csv.py`: reads the CSV files as a scorer would -> `test_report.md`. Format; order against the real labels on the 7 labelled volumes;
  agreement with two other label-free orders on every volume, listing the volumes to look at.
- **Result:** format passes; rows against real labels 0.92 placenta (2 volumes) and 0.89 vesicles (5 volumes), the judge's known numbers
  (the judge's own placenta figure is 0.93: it ties the two byte-identical WL011 masks, which a list of rows cannot);
  the only volumes where the order is in doubt are placenta WL006 and WL007 (`docs/notes/2026-12-16-claude-looks-placenta.md`).
- **Still open:** the format is our reading of the organisers' text (one file or two, top row best, file name without folder).
  To switch the order of a dataset, change the sort key in `make_csv.py` (the cached scores hold the judge, the vote rule and median overlap).
- `truth_metric_check.py` -> `truth_metric_report.md`: the judge's order scored against six ways of measuring true quality (Dice, IoU, precision,
  recall, surface Dice, object F1) on the 7 labelled volumes. Holds for overlap (0.89, 0.93) and for borders on vesicles (0.87); not for borders on
  placenta (0.34) or object counts (about 0.1). The organisers do not say which measure they use.
