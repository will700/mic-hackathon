# Lamella failures: where the judge does not put the proofread mask first

_2026-12-16, Fred. Status: in use._

A viewer for the images where the judge ranks a model's mask above the proofread one, so we can see why and tag causes.

## The two splits

Scores in this folder are **not comparable** with team numbers on all 132 dev images or on the 37 locked images.

| Split | Part | Images | Sequences | Use |
|---|---|---|---|---|
| Team (Yoel, 15 Dec), `shared/splits/lamella_split.json` | dev | 132 | 42 | work on |
| | locked (holdout) | 37 | 15 | final check, never opened here |
| Fred (16 Dec), `split.csv`, divides the 132 dev images | look | 65 | 21 | open, tag, find ideas |
| | check | 67 | 21 | only scored, never shown |

- Fred's split goes by whole milling sequence, so lookalike pictures stay in one half.
- Fewer images mean more uncertainty. One sequence alone can lift version 5's per sequence score from 48% to 53% (a 10% gain), so
  smaller gains may be luck.
- The halves were drawn at random until they matched on images, 16 bit sequences and version 5's failures. Version 5 scoring alike
  on both halves is by design and proves nothing.
- The check half is only a clean test for ideas found after 16 December. Earlier work, version 5 included, used all 132 dev images.
- Give every percentage its base, for example "look half, n = 65".

## Files

- `viewer.py`, `viewer.ipynb`, `start_viewer.bat`: the viewer in Jupyter.
- `web_page.html`, `build_web.py`: the web viewer. `python build_web.py` writes `web/` (look half only) and checks that nothing else is in it.
- `prepare.py`, `seeds.py`: make `split.csv`, the scores and the differences. Never redraw `split.csv`.

## Results

All results, also those that did not work: `docs/notes/2026-12-16-fred-lamella-failures.md`.

- `lines/`: do borders follow lines in the image (`lines_test.py`), carry on straight (`sides_test.py`), and should faint ones count less
  (`weights_test.py`)? `why_0121.py` and `cap_test.py`: which pixels decide version 5's pick.
  `report.py` compares a scores file with version 5; `figure.py` draws img_0121.
- `failures.py`: how the judge's pick differs from the proofread mask on every failure.

Not in git: `web/` (dataset images), pictures, and Fred's tags.
