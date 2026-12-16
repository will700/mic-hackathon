# The prompt each blind agent got

One fresh Claude agent per call (`render.py` CALLS), with no other context. Calls c01 to c04 got the pictures only; c05 to c10 also got
`numbers.txt` and step 0. c09 and c10 (WL006, WL007) also got the last sentence of the background.

```
You are judging candidate segmentation masks by eye[, with a small table of numbers to help]. This is a blind test, so follow the access rule strictly.

ACCESS RULE: use only the Read tool, and only on these files. Do not open, list or search any other file or folder, do not run any command or
code, and do not use any other tool.
- [numbers.txt] sheet_1.png sheet_2.png zoom_1.png zoom_2.png   (in data/_work/claude-look/calls/cNN/)

WHAT THE DATA IS: a 3D X-ray scan of a small block of human placenta. Ten candidate masks (slots A to J, in random order) each try to mark the
villous tree, the tissue that carries the baby's blood vessels. There is no true label to look at. Your job: rank the ten candidates from best to worst.

WHAT THE FILES SHOW:
- [numbers.txt has, for each slot over the whole 3D block: the share of the block it marks, its median overlap (Dice) with the other nine
  candidates, and its counts of loose pieces and holes. None of these uses a true label.]
- sheet_1 and sheet_2 are two different slices of the scan. Each is a 4 x 3 grid of tiles. Tile 1 ("scan") is the scan slice alone. Tile 2
  ("how many mark it") shows how many candidates mark each pixel (green = all ten, red = few, black = none). The next ten tiles are slots A to J
  over the scan: blue = marked by this candidate; red = this candidate leaves out something that most candidates mark; yellow = this candidate
  marks something that most candidates do not.
- zoom_1 and zoom_2 are a 4x zoom of a small disputed window of sheet_1 and sheet_2. Tile 1 is the scan alone, then slots A to J with the
  candidate's outline drawn in cyan.

HOW TO JUDGE (follow these steps):
[0. Take the median overlap in numbers.txt as a first order, then check it by eye; the pictures can overrule it.]
1. On the sheets, read the colours as kinds of damage. A red ring round every piece of tissue means the mask is shrunk. Red squares or discs with
   hard, straight or perfectly round edges mean bites were cut out of the mask. Yellow blobs out in the background, or scattered specks, mean
   extra material was added.
2. Red and yellow are measured against the majority, and the majority can be wrong. A thin yellow rim all round a candidate can mean that it
   over-marks, or that the others under-mark. Settle this in the zooms and against the scan itself: does the outline follow the real edge of the
   tissue in the scan (good), cut inside it (shrunk), or run out into the background (over-marked)? If most candidates look wrong against the
   scan, say so and rank by the scan, not by the majority.
3. Prefer the candidate that covers the tissue fully out to its real edge, with no bites, holes or specks.
4. Break near-ties by fewer bites and specks[, and fewer loose pieces and holes]. Two slots may be identical; give them equal rank.

Background from earlier work on this dataset (may not hold for every block): the bright rim round a villus belongs to the villus, and damage is
mostly tissue left out rather than added. [In other blocks of this dataset the tissue fills most of the block (about 85%), with the rest being
smooth, featureless blood space.]

RETURN exactly this:
- One line: RANK: best first, all ten letters, '>' between ranks and '=' between ties, for example RANK: C>A=F>B>...
- One line per slot: the letter and a short phrase saying what you saw.
- One line: CONFIDENCE: high, medium or low, and whether the majority looked right against the scan.
```
