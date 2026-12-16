# Placenta set: what the files are and a first look at the candidates

_2026-12-15, Will with Claude. Source: the files in `data/placenta/Hackathon/`, read with
`shared/explorer/prep/samples.py` and a one-off scoring of the 10 candidates of WL011 against its true
label at full resolution, plus md5 of all 200 candidate files. Status: computed on one case with the answer
(WL011); WL019 not scored yet._

The placenta candidates all leave out part of the tree, some carry hard-edged squares and discs that look pasted in,
and 4 pairs of candidate files are exact copies of each other.

## What the files are

- **Volumes:** 20 (`image/WL001.tif` to `WL020.tif`), each 512 × 512 × 512, float32 scaled 0 to 1, 512 MB per file,
  one TIFF page per slice. No voxel size in the TIFF headers, but **confirmed `0.81 µm` isotropic** in the parent BioImage Archive study `S-BIAD4303` (see below).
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

## All 20 volumes and the second answer (added 15 Dec, Yoel with Claude)

Source: `shared/explorer/prep/placenta.py` on all 20 volumes; overlap numbers exact on the 512 grid, shape numbers
at half size. Results in `data/_web/placenta/index.json`. Only 20 candidates in 2 volumes have a true score, so
treat every correlation as a hint.

- **WL019 scored too.** The true label covers 86% of it. True Dice of its 10 candidates: 0.82 to 0.94 (WL011: 0.73
  to 0.91).
- **Same damage pattern in both.** 6 of 10 candidates have precision exactly 1.000 (they only leave parts out);
  none has recall 1.000. Every one of the 20 volumes has at least 2 candidates lying exactly inside another.
- **Agreement with the other candidates ranks them only roughly:** rank correlation with true Dice 0.89 (WL011) and
  0.62 (WL019), and the candidate that agrees most is the truly best one in 0 of 2.
- **Marked volume does about as well (0.90 and 0.57),** but only because most candidates are subsets of the answer,
  so bigger means closer. It would fail on a candidate that marks too much.
- **Tree-shape numbers do not separate good from bad here.** Surface over volume is the best (-0.45 on average);
  pieces, specks, holes and largest-piece share are all weaker than 0.31. "One connected piece" is not a safe
  rule: at half size WL011's true label has 525 pieces and 911 holes, WL019's has 3 pieces.
- **Two odd volumes:** in WL006 and WL007, eight candidates mark only 1 to 5% of the block and two mark 67 to 89%.
- **A prediction number means nothing across volumes:** numbers 001 to 200 are each used once.

## Source-archive metadata (`S-BIAD4303`, checked 16 Dec, Will with Gemini)

Zenodo `24831145` declares `IsPartOf` BioImage Archive [`10.6019/S-BIAD4303`](https://www.ebi.ac.uk/biostudies/studies/S-BIAD4303) (79 scan sets; read study metadata via BioStudies API only — **do not download its masks**, as they likely include the 18 held-out ground truths).

- **Voxel size and imaging:** Diamond Light Source beamline I13-2, filtered polychromatic X-rays (8–30 keV), ×8 optical magnification, **`0.81 µm` isotropic pixel size**, 3,001–4,501 projections over 180°, 80–200 ms exposure, filtered back projection.
- **Specimen prep:** ~3 × 3 × 9 mm punch biopsies from Caesarean-section human placentas (normal and pathological outcomes such as chronic hypertension / delayed villous maturation; some maternally perfused, some unperfused), **embedded in wax**. This explains the sample-preparation artefacts noted on the updated 1.8 brief.
- **How the true labels were produced:** segmented with **Volume Segmantics** (`rosalindfranklininstitute/volume-segmantics`), a PyTorch 5-layer U-Net with ConvNeXtV2 Base or Large encoder trained as a 2D multi-axis model (slices from 3 axes, merged; 8 epochs frozen + 5 unfrozen; `0.3 BCE + 0.7 Dice`), then **manually postprocessed in Napari** to fix *"incorrect voids or over-segmentation"* (matching the straight-line hand-edited edges seen in WL011).
- **Downstream measurements RFI computes on these masks:** volume, surface area, pore-throat analysis, and skeletonisation (useful context for fitness-for-purpose framing).

## Where to look

The Placenta tab of https://seg-explorer.vercel.app (every volume, all candidates, 3D) and the Samples tab of the explorer (`shared/explorer/web/views/samples.js`), placenta section; pictures from
`shared/explorer/prep/samples.py`.
