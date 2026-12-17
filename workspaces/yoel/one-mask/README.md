# The error map of one lone mask: is it worth showing?

16 Dec 2026, agent K with Yoel. Source: own runs on the 132 lamella `dev` images and the 5 labelled vesicle volumes, judge v6. Status: lamella finished; vesicles and placenta with the model file not measured.

**17 Dec (agent I, with Yoel): the app has no model file any more, so it shows no error map for one or two masks of a lamella, vesicle or placenta.** The table below is why we tried. Judge v7 has a new map for one lamella mask without
a model (EM-3, `shared/night2/out_em3_red_calibration.md`). We looked at it on ten dev images at the size of the page. At its own strength (0.2% red, 16% of that right) it is a few pale hairlines in most of them, empty in one, and in `img_0112` the
biggest, darkest place is a piece of lamella that is marked right. Made stronger (gamma 0.75) it outlines nearly every border. It clearly helps in about three of ten. So it stays hidden. It is still in the judge's answer, for who wants it.

Without the model file the map of one mask is of no use and the app hides it. With the file, for one lamella mask, the app shows the map and asks about no places.

| One mask | Red, of the image | Really wrong, of the red | Red, of what is wrong | Real mistakes among the first 3 places |
|---|---|---|---|---|
| Lamella, no file (396 masks) | 18% | 1.7% | 64% | 0.5% |
| Lamella, the shipped file, which has seen these images | 1.4% | 28% | 64% | 23% |
| **Lamella, models that had not seen the milling sequence** | 2.6% | **19%** (16 to 22) | **62%** (59 to 65) | **15%** (11 to 20) |
| Vesicles, no file (40 masks, 5 volumes) | 0%, always empty | | 0% | 0 |

Only 0.5% of an image is really wrong, so 19% is about forty times luck: worth a look. But 85 of 100 places we would ask about are no mistake, so nobody is asked.

- **In the app since v6 came in:** the same map to the last digit (checked on 12 masks, 21:50), so these numbers hold.
- **Run it:** `measure.py` (the map through the app, one mask at a time), `train_folds.py` (the fold models), `report.py` (the table).
- **The fair row** was made on Will's workstation: `shared/compute/results/yoel-one-mask-folds/report.md`.
- **Not measured:** vesicles and placenta with the file, and two masks. There the app still asks about places.
