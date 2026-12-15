# Placenta set: what the files are and a first look at the candidates

_2026-12-15, Will with Claude. Source: the files in `data/placenta/Hackathon/`, read with
`workspaces/will/samples-page/prep_samples.py` and a one-off scoring of the 10 candidates of WL011 against its true
label at full resolution, plus md5 of all 200 candidate files. Status: computed on one case with the answer
(WL011); WL019 not scored yet._

The placenta candidates all leave out part of the tree, some carry hard-edged squares and discs that look pasted in,
and 4 pairs of candidate files are exact copies of each other.

## What the files are

- **Volumes:** 20 (`image/WL001.tif` to `WL020.tif`), each 512 × 512 × 512, float32 scaled 0 to 1, 512 MB per file,
  one TIFF page per slice. No voxel size in the files.
- **Candidates:** exactly 10 per volume (200 in all), `segmentations/WLnnn_pred_xxx.tif`, uint8 0/1, same grid.
- **Answers:** 2 volumes, `sample_groundtruth/WL011_gt.tif` and `WL019_gt.tif`, uint8 0/1.
- **The label is large:** 85% of WL011 is 1. The unlabelled 15% are smooth, featureless patches in the image, which
  fits them being the maternal blood space and the label being the villous tissue. `[?]` organisers to confirm.

## The candidates (WL011, 10 candidates)

| | Range |
|---|---|
| Dice with the truth | 0.73 to 0.91 (best 039, worst 190) |
| Share of the true label missed | 15% to 42% |
| Volume added outside the true label | 0% for 6 of 10, at most 5% |

- **Every candidate under-labels.** None adds much; all leave a lot out.
- **Hard-edged squares and discs** show up in the map of where candidates agree (middle slice), shapes no network
  draws. Like the vesicle set (`2026-12-15-vesicle-first-numbers.md`), the candidates look like the truth with
  damage applied on purpose.
- **Piece counts vary hugely:** from 6 pieces (061) to 310,525 (035/073), against 6,646 in the truth.
- **The truth itself:** one connected piece holds 99.96% of it (counted at half resolution); the other pieces are
  specks. Its edges step in straight lines in places, which looks like hand correction.

## Identical candidate files

md5 of all 200 candidates finds 4 pairs that are byte-for-byte the same:
`WL011_pred_035 = WL011_pred_073`, `WL019_pred_017 = WL019_pred_030`, `WL010_pred_009 = WL010_pred_152`,
`WL010_pred_081 = WL010_pred_087`. Two of the four are in the two volumes that have the answer. A ranking should
give copies the same score, and copies inflate each other's agreement. The vesicle set has none.

## Where to look

The explainer page (private artifact, ask Will for access): https://claude.ai/artifact/KEsdA3ceLK7UKwxoEavyZ7,
placenta section. Source: `workspaces/will/samples-page/`.
