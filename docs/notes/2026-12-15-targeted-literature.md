# Targeted literature: physics ranges, related work, outside-model data overlap, boundary tolerance

_2026-12-15, Will with Claude (searches run by lightweight agents, then checked for consistency by Claude). Source: web
search; each line says whether the page was opened or only seen in a search snippet. Status: first pass, good enough to
start the physics sheet and a related-work slide; snippet-only numbers must be opened before they are quoted._

Four focused questions that the broad survey (`2026-12-15-label-free-evaluation-techniques.md`) did not answer. Short
version: no published tool judges lamella, vesicle or placenta masks without a true answer; the outside 3D models cannot
have seen our vesicle tomograms; vesicle and lamella ranges are found, placenta ranges are not yet.

## 1. Physics ranges (for track 7, the physics sheet)

**Vesicles (cryo-ET synapses)**

| Quantity | Value | Source | Sure |
|---|---|---|---|
| Docked vesicle outer diameter | 43.9 ± 5.3 nm (SD) | [Radhakrishnan et al. 2021, PNAS](https://pmc.ncbi.nlm.nih.gov/articles/PMC7865176) | opened; spherical 3D classes only |
| Lipid bilayer thickness | about 5 nm | same | opened |
| Primed vesicle to membrane, gap between bilayers | 6 nm or less (75% of side views) | same | opened |
| Tethered vesicle gap | 8 to 20 nm (25%) | same | opened |
| Two vesicle populations near the active zone | about 29 and 41 nm | Science 2025, [PubMed 41100620](https://pubmed.ncbi.nlm.nih.gov/41100620/) | snippet |
| Analysis window used in past studies | within 250 nm of the active zone | [CryoVesNet, JCB 2025](https://rupress.org/jcb/article/224/1/e202402169/277040) | opened |

Our tomograms are mouse hippocampus (see section 3). Converting needs the voxel size, which our files do not carry
(`2026-12-15-vesicle-first-numbers.md`). If it is the source paper's 15.84 Å, a 44 nm vesicle is about 28 px across and a
bilayer about 3 px.

**Lamella (cryo-FIB)**, all from [Zachs et al. 2020, eLife](https://pmc.ncbi.nlm.nih.gov/articles/PMC7082125), opened:
final target 100 to 250 nm; measured final 117 to 379 nm (mean 243 automated, 258 manual); about 500 nm after rough
milling; milling steps designed at 2 µm, 1 µm, 500 nm, 300 nm. The platinum layer thickness is not reported (gas injection
for 45 s). Snippet only: target 100 to 200 nm, about 12 µm wide, 15 to 20 µm long (Waffle method protocol).

**Placenta: not found yet.** Mayhew 2006 ([PMC2100236](https://pmc.ncbi.nlm.nih.gov/articles/PMC2100236), opened)
gives only regressions. Snippet only: villi 65% of placental volume against 35% intervillous space; terminal villi
179 ± 45 cm³ and 12 ± 2 m² per placenta. Still needed: terminal and intermediate villus calibre in µm, surface per volume,
and synchrotron micro-CT values (try [bioRxiv 2020.12.07.411462](https://doi.org/10.1101/2020.12.07.411462) and Mayhew
1994, J Anat 184:535). Our WL011 label is 85% foreground, well above 65%, which fits the open question of whether the label is
the villous tissue.

## 2. Related work: who already judges masks without a true answer

| Field | Closest work | Judges masks without truth? |
|---|---|---|
| Lamella | AutoLamella / OpenFIBSEM (active-learning retraining); Glen et al. 2026 "Adaptive Milling" bioRxiv (segmentation drives a stop or continue rule; DOI reported as 10.64898/2026.09.20.752565, which is not bioRxiv's usual prefix, so check it before citing); SerialFIB, Berger et al. 2020 | No: they control the milling, and their segmentation is trained with labels |
| Vesicles | CryoVesNet (flags outlier vesicles by radius, membrane thickness and brightness with a Mahalanobis distance); MemBrain v2; SynapseNet | Partly (CryoVesNet's outlier flags). None reports a measured quality score |
| Placenta | Tun et al. 2021 (synchrotron micro-CT U-Net, [PMC8169212](https://pmc.ncbi.nlm.nih.gov/articles/PMC8169212)); PlaNet-S (MRI) | No placenta quality check found in two searches |
| General medical | Reverse Classification Accuracy (Valindria 2017, [arXiv 1702.03407](https://arxiv.org/abs/1702.03407)); Robinson et al. 2019 UK Biobank ([arXiv 1901.09351](https://arxiv.org/abs/1901.09351)); Zenk et al. 2025 failure-detection benchmark ([arXiv 2406.03323](https://arxiv.org/abs/2406.03323)): agreement between ensemble members works best; EvanySeg 2024; ConfIC-RCA 2025 | Yes, one mask per case, medical images only; RCA needs a labelled reference set |

**What is new in ours (to check against full texts before claiming):** one system for three microscopy modalities;
ranking several candidate masks per case; region flags plus a review queue; tested against truth on a held-out split. Our
physics checks must cite CryoVesNet's outlier flags and go beyond them. Zenk's "agreement wins" matches our 3D result and
contrasts with lamella, where the models share mistakes.

## 3. Do the outside models' training data include our vesicle tomograms? No overlap found

Our vesicle data: Glynn, Smith et al. 2025, "A generalizable and targeted molecular biopsy approach for in situ cryogenic
electron tomography of vitreous brain tissue", Cell Reports Methods 5:101080 (Grange lab, Rosalind Franklin Institute),
mouse hippocampus CA1. Data: EMDB EMD-55442 and EMPIAR 13281, 13287, 13288, 13301, 13304, 13314, released in 2026.

| Model | Trained on | Overlap |
|---|---|---|
| SynapseNet | Room-temperature TEM of mouse hippocampal slices and cultures, plus fixed tomograms (Zenodo 14330011, Dec 2024); cryo-ET used only for evaluation | No |
| CryoVesNet | Rat synaptosomes, EMPIAR-12195, Bern, released Nov 2024 | No |
| MemBrain-seg | Zenodo 7739793 (Mar 2023), contents not described | Unclear, but the release predates the Glynn data |
| micro-sam | Light and electron microscopy (mitochondria, nuclei), mostly 2D | No (training list not fully checked) |

So outside-model results on our vesicles can be trusted on this point, unless a model was retrained on 2026 data.

## 4. Boundary tolerance (for idea E2 in `2026-12-15-ambitious-ideas.md`)

- Surface Dice ([Nikolov et al., arXiv 1809.04430](https://arxiv.org/abs/1809.04430), opened): the tolerance per organ is the
  95th percentile of distances between several experts' outlines of the same scans (CT, radiotherapy).
- **No published electron microscopy study gives that distance in nm.** Overlap between annotators in cryo-ET is low:
  microtubules 69 ± 5%, mitochondria 43 ± 9%, actin 27 ± 6% ([PMC5111626](https://pmc.ncbi.nlm.nih.gov/articles/PMC5111626)).
- So we must measure our own: two of us redraw the same few lamella images and vesicle slices, and take the 95th percentile
  of the distance between outlines.
- Placenta: only whole-organ ultrasound figures (Zimmer et al. 2022), not villi.
