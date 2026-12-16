# E54: given vesicle masks at and past judge v6's switch to STAPLE (6+ masks since 113ece8b)

_16 Dec 2026, 22:54 UK, Will's day run (headless Claude). Status: done. Code `boundary.py`; cache `data/_work/dayrun/e54/`._

**Answer: STAPLE is still weak at 6 given masks; from 7 it is level. Suggest v6 keeps the average of ranks up to 6 masks and uses STAPLE from 7.** 42 loop + sealed vesicle volumes, 8 draws per size, truth = each given mask's fixed leave-one-out Dice: average of ranks minus STAPLE +0.30 (+0.24 to +0.35) at 5 masks, **+0.13 (+0.08 to +0.18) at 6**, -0.03 (-0.06 to +0.01) at 7, -0.03 at all 8.

- **Nothing measured is lost by moving the switch:** real labels at 6 masks (E41b, 5 volumes): STAPLE 0.74, average 0.71, level; our own models' masks at 5 and 7 (E41b): STAPLE 0.86 / 0.87, average 0.86 / 0.86, level.
- **Caveat on this truth:** the vote of the other given masks favours scores built on agreement. It ranks median overlap first at every size, and above STAPLE even with all 8 masks, the reverse of real labels (E41b: STAPLE 0.98, median 0.90). Read the median column with that in mind; the STAPLE vs average comparison is less affected (the average is half agreement).
- **The 8-mask submission is unaffected** (STAPLE with all 8, as before).

42 volumes.

| masks | staple | median | average of ranks | average minus staple (95% interval) | first is best: staple / median / average |
|---|---|---|---|---|---|
| 5 | 0.43 | 0.79 | 0.73 | +0.30 (+0.24 to +0.35) | 51% / 59% / 46% |
| 6 | 0.61 | 0.80 | 0.74 | +0.13 (+0.08 to +0.18) | 44% / 56% / 41% |
| 7 | 0.81 | 0.85 | 0.78 | -0.03 (-0.06 to +0.01) | 51% / 68% / 40% |
| all 8 | 0.83 | 0.88 | 0.80 | -0.03 (-0.07 to +0.01) | 74% / 88% / 36% |