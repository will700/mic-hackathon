# E49: is judge v6's 16-bit lamella gain robust to its erode_r setting?

_16 Dec 2026, 19:53 UK, Will's day run (headless Claude). Test queue item `v6-16bit-erode-sensitivity`. Status: done. Code `erode_sweep.py` (judge_v6 unchanged except erode_r forced); rows `e49_rows.csv`._

**Answer: yes, it is not one lucky setting, but it rests on 6 milling sequences, so quote it with its interval.** With 4 given masks on the 19 16-bit dev images, the corrected mask comes first in 63 to 68% of images for every erode_r from 1 to 5 (r = 3 as shipped: 68.4% per image, 70.4% per sequence, 95% interval 37 to 98%; luck 25%). Without erosion (r = 0) 42%. E21's 26% (judge v5, `energy_l1`) and "nothing works on 16-bit" are superseded for ordering: v6 does better than luck there, with a wide interval.

- **Where it comes from:** sequence c26 (9 of the 19 images) gives 7 of 9 with r >= 1; c20 (6 images) stays at 2 of 6 for every setting; c56 misses at every setting. Erosion turns 4 images from miss to hit (img_0033 from r = 3; img_0118, 0151, 0165, 0067 from r = 1) and breaks none.
- **8-bit:** r = 0 (as shipped) is best: 72.6% per image, 60.2% per sequence; erosion lowers it slowly (r = 5: 68.1% / 54.2%). So v6's split (r = 3 on 16-bit, 0 on 8-bit) matches the data, as Yoel's agent found.
- **Not tested here:** the other two parts of v6's 16-bit change (IQR normalisation, the 3-of-4 class rule) were also designed with these images in view; with 6 sequences there is no held-out way to check them. The Review advice for Accept on 16-bit still stands (E21: no Accept limit was checked there).

| bits | erode_r | images | per image | per sequence (95% interval) |
|---|---|---|---|---|
| 8 | 0 | 113 | 72.6% | 60.2% (45.7% to 74.2%) |
| 8 | 1 | 113 | 72.6% | 60.4% (45.9% to 74.1%) |
| 8 | 2 | 113 | 70.8% | 58.7% (43.5% to 73.3%) |
| 8 | 3 | 113 | 70.8% | 58.7% (43.5% to 73.0%) |
| 8 | 4 | 113 | 70.8% | 58.7% (43.4% to 72.9%) |
| 8 | 5 | 113 | 68.1% | 54.2% (39.4% to 69.3%) |
| 8 | as shipped | 113 | 72.6% | 60.2% (46.5% to 74.1%) |
| 16 | 0 | 19 | 42.1% | 45.4% (12.0% to 78.7%) |
| 16 | 1 | 19 | 63.2% | 67.6% (34.3% to 98.1%) |
| 16 | 2 | 19 | 63.2% | 67.6% (34.3% to 98.1%) |
| 16 | 3 | 19 | 68.4% | 70.4% (37.0% to 98.1%) |
| 16 | 4 | 19 | 68.4% | 70.4% (38.9% to 98.1%) |
| 16 | 5 | 19 | 68.4% | 70.4% (37.0% to 98.1%) |
| 16 | as shipped | 19 | 68.4% | 70.4% (37.0% to 98.1%) |