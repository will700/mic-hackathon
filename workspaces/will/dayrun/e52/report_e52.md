# E52: judge v6 with one lamella mask: does its claimed 0.887 for spotting bad masks hold?

_16 Dec 2026, 20:13 UK, Will's day run (headless Claude). Status: done. Code `one_lamella_v6.py` (judge_v6._few_lamella unchanged, no weights needed for its order); rows `e52_rows.csv`._

**Answer: yes, and it beats the day run's best one-mask lamella check.** Spotting the worst quarter of the 396 given model masks one at a time: v6 0.896 (0.827 to 0.941), loose pieces (`shape_frag`) 0.837, difference +0.059 (+0.017 to +0.114, sequences redrawn). Most of it is v6's physics part (0.887: loose lamella, loose platinum, holes, fragments); its edge part alone is 0.761. The brief's "nothing beats loose pieces for one lamella mask" is superseded by v6.

**Fold-clean (E52b, `folds.py`):** with the ten scales fitted on four dev folds and the fifth scored, AUROC 0.888 (0.813 to 0.937), against 0.896 with the shipped scales, matching v6's own claim (0.887). Refitting on all 396 masks reproduces v6's constants (edge 0.7046 / 0.0683 vs 0.7048 / 0.0676; the others identical), so their derivation is confirmed. Three of the five scales are near zero (loose lamella, loose platinum, holes), so those features act as yes/no flags (any loose piece or hole puts them at the -4 clip).

Earlier caveat, now answered by E52b: v6's feature scales (median and spread, `LAMELLA_1M_STATS`) were fitted on these 396 masks, and the five features were chosen on these images (v6 says in folds; not rechecked here). The scales are 10 numbers and only set how the five features are averaged, so the gain is unlikely to be mostly in-sample, but the clean number would come from the lamella holdout, which the team keeps for a final check.

396 masks, 42 sequences; bad = accuracy below 0.9957.

| rule | AUROC (95% interval, sequences redrawn) |
|---|---|
| v6 | 0.896 (0.827 to 0.941) |
| physics | 0.887 (0.820 to 0.933) |
| edge | 0.761 (0.643 to 0.860) |
| shape_frag | 0.837 (0.735 to 0.909) |

v6 minus shape_frag: +0.059 (+0.017 to +0.114)