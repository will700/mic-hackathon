# Judge v7 candidate under disturbance (measurement only)

_17 Dec, Night 2 runner. `shared/night2/robustness_v7.py`, 819 s. Lamella: 132 dev images, 4 given masks; 3D: labelled volumes, all given masks._

| Lamella disturbance | Corrected first, per image | Per sequence (95%) | Same first pick as clean |
|---|---:|---:|---:|
| clean | 72.0% | 61.7% (48.2–74.6) | 100.0% |
| noise5 | 72.0% | 61.7% (48.2–74.6) | 100.0% |
| noise15 | 71.2% | 61.4% (47.9–74.3) | 97.0% |
| blur1 | 70.5% | 61.7% (48.8–74.3) | 93.9% |
| blur2 | 68.9% | 58.2% (44.9–70.6) | 91.7% |
| bright20 | 72.0% | 61.7% (48.2–74.6) | 100.0% |
| contrast06 | 72.0% | 61.7% (48.2–74.6) | 100.0% |
| 16bit | 70.5% | 60.3% (47.0–73.3) | 83.3% |
| shift_all | 40.9% | 32.9% (20.8–45.3) | 60.6% |
| shift_one | 3.8% | 3.9% (0.0–9.9) | 27.3% |

`shift_one` shifts only the corrected mask by 4 px, so a judge that sees the image should stop putting it first.

| 3D, Spearman of rank vs true Dice | clean | noise 15% | blur 1.5 |
|---|---:|---:|---:|
| vesicle (5 labelled vols) | 0.976 | 0.976 | 0.976 |
| placenta (2 labelled vols) | 0.957 | 0.957 | 0.951 |
