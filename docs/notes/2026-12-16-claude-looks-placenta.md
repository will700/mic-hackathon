# Placenta: can Claude rank the masks by looking at pictures?

_2026-12-16, Will with Claude. Source: `workspaces/will/claude-look/` (`render.py`, `prompt.md`, `answers.json`, `score.py`, `report.md`); ten
blind Claude agents, one pass, on WL011 and WL019 (real labels) and WL006 and WL007 (no label). Status: done; nothing changed in the judge._

Given pictures and a small table of label-free numbers, Claude picked the truly best mask in 4 of 4 rankings on the two labelled volumes, but
it orders the full list worse than judge version 5, and the 3D task is scored on the order.

## Why

Will asked Claude which WL014 candidate was best. Claude rendered a slice with the disagreements coloured, zoomed in on the outlines and picked
file 160. Will asked whether that way of looking finds the right answer where we have one.

## The test

- **Pictures** (`render.py`): for one volume, two slices as a grid (scan, how many candidates mark each pixel, then each candidate with red where
  it leaves out what most mark and yellow where it marks what most do not), and a 4x zoom of the most disputed window with each outline.
- **Blind:** each call shuffles the ten candidates into slots A to J; no volume name, file number or label is shown. A fresh Claude agent gets
  only those files and a fixed prompt (`prompt.md`) with the steps Claude used on WL014, written before any of these volumes was rendered.
- **Two conditions:** pictures only; pictures plus numbers (share of the block marked, median overlap with the other nine, loose pieces, holes).
- **Two slice sets** per labelled volume, fixed beforehand (slices 130 and 300; 215 and 420). So 8 rankings on WL011 and WL019, and one each
  on WL006 and WL007.

## Against the real labels (WL011, WL019)

Order = rank correlation with the true Dice inside the volume. Lost = true Dice of the best mask minus that of the pick.

| Who ranks | Rankings | Mean order | Picks the best mask | Mean lost |
|---|---|---|---|---|
| Claude, pictures and numbers | 4 | 0.80 (0.56 to 0.95) | 4 of 4 | 0.000 |
| Claude, pictures only | 4 | 0.60 (0.35 to 0.75) | 2 of 4 | 0.016 |
| Judge version 5 | 2 | 0.93 | 1 of 2 | 0.012 |
| Overlap with "at least 3 of the other masks" | 2 | 0.98 | 2 of 2 | 0.000 |
| Median overlap with the others | 2 | 0.64 | 0 of 2 | 0.033 |
| Bigger mask is better | 2 | 0.74 | 0 of 2 | 0.038 |

- **The look is good at the top and poor in the middle.** With numbers it found the best mask every time, including WL011, where the judge and
  median overlap pick the third best. Its order of the whole list is below the judge's in all 4 rankings (0.56 and 0.85 against 0.89; 0.83 and 0.95 against 0.96).
- **The numbers matter.** Pictures alone depend on the slices shown: order 0.35 to 0.75, best mask in 2 of 4.
- **It is not stable.** Claude's four rankings of the same volume agree with each other at 0.75 (WL011) and 0.55 (WL019).
- **What the look saw that plain agreement misses:** in 7 of 8 rankings the agent said the majority is too thin at the edge of the tissue and
  moved the fuller masks up. That is the same correction the "at least 3 of the others" rule makes with no pictures, and that rule does better.
- **4 rankings are not 4 cases.** There are two labelled volumes; two slice sets of one volume are not independent. These volumes have also
  been scored several times by other checks.
- **Cost:** about 100,000 tokens and 1 to 5 minutes per volume per ranking.

## WL006 and WL007: the rules disagree completely, and there is no label

In both volumes eight masks mark 1 to 5% of the block and two mark 67 to 89%.

| | Puts the two big masks |
|---|---|
| Judge version 5 (image-weighted vote) | first (0.86 to 0.91; the eight small masks 0.02 to 0.10) |
| Median overlap, and "at least 3 of the others" | last (0.02 to 0.11; the small masks 0.69 to 0.94) |
| Claude, WL006 (confidence medium) | first: "the scan is textured tissue almost edge to edge; eight masks mark nothing in either slice" |
| Claude, WL007 (confidence low) | last: "could not settle whether the block is mostly tissue; the big masks' edges are straight streaks that follow nothing in the scan" |

- **This matters for the submission.** The 3D task is scored on the order inside each volume, and the rule that does best on the two labelled
  volumes ("at least 3 of the others") orders these two volumes the opposite way to judge version 5. One of them is badly wrong on 2 of 20 volumes.
- **What the scan shows (Will's Claude, not blind):** both blocks look like solid textured tissue with small dark gaps. In WL007 the eight small
  masks mark one small bright object. In the labelled volumes the true label covers 85 to 86% of the block. That favours the big masks, but the
  big masks' outlines are streaky. `[?]` organisers: what is the label in WL006 and WL007?

### A model that never saw them sides with the big masks (added 16 Dec, 13:25)

`workspaces/will/claude-look/reference_on_odd.py`: the day run's loop reference model, trained on the vote of the given masks of 11 other
placenta volumes (not WL006, WL007, WL011 or WL019), run on both odd volumes.

| Volume | The model marks | Overlap (Dice) with the two big masks | With the eight small masks |
|---|---|---|---|
| WL006 | 80% of the block | 0.84, 0.86 | 0.02 to 0.04 |
| WL007 | 69% of the block | 0.84, 0.86 | 0.06 to 0.10 |

- **Controls:** on WL011 and WL019 it marks 87% and 82% (true labels 85% and 86%) and puts the truly best mask first in both; on two ordinary
  volumes (WL013, WL015) it marks 41% and 43%, as their best-agreeing masks do. So it does not simply mark everything.
- **So three things now say the big masks are right:** judge version 5, this model, and the share of tissue in the labelled volumes. Against:
  the vote rules, which only count heads, and one low-confidence look by Claude on WL007.
- **Not proof.** The model learned "tissue is the textured material" from the same kind of masks, as the judge's image weighting does. Only the
  organisers or a specialist can settle it.
- **What follows for the 3D CSV:** order placenta with judge version 5, not with "at least 3 of the others". The vote rule gains 0.05 in order
  on the two labelled volumes and would turn these two volumes upside down.

## How to use this

- **Not as the ranker.** The judge orders better, costs nothing and gives the same answer twice.
- **As a second opinion on the first place,** or to say in words what is wrong with a mask, for a volume a person will look at anyway.
- **As a flag for "the majority looks wrong against the scan".** It raised that on WL006 and gave low confidence on WL007. Those are the two
  volumes where the rules disagree. Untested as a detector: every other volume it saw was a normal one.
- **Not tested:** vesicles, lamella, more than one model or prompt, a majority vote over several looks.
