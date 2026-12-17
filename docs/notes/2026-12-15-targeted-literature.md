# Targeted literature: physics ranges, related work, outside-model data overlap, boundary tolerance

_2026-12-15, Will with Claude (searches run by lightweight agents, then checked for consistency by Claude). Source: web
search; each line says whether the page was opened or only seen in a search snippet. Status: first pass, good enough to
start the physics sheet and a related-work slide; snippet-only numbers must be opened before they are quoted._

_Updated 2026-12-16, Will with Claude: a quick second pass after the overnight and day runs (four Haiku agents with web
search, each told to open pages and quote; Claude then spot-checked five of the hits by web search and corrected one).
It fills the placenta ranges, checks the citations below, and adds sections 5 and 6. Status of the new lines: read
by a small model, mostly from abstracts, so **open the paper before quoting a number or a sentence from sections 5 and 6**._

Four focused questions that the broad survey (`2026-12-15-label-free-evaluation-techniques.md`) did not answer. Short
version: no published tool judges lamella, vesicle or placenta masks without a true answer (still true after a second
search on 16 Dec, but two microscopy papers that choose between segmentation methods without truth must be cited,
section 5); the outside 3D models cannot have seen our vesicle tomograms; vesicle, lamella and now some placenta ranges
are found; the published record agrees with what our runs found (section 6).

## 1. Physics ranges (for track 7, the physics sheet)

**Vesicles (cryo-ET synapses)**

| Quantity | Value | Source | Sure |
|---|---|---|---|
| Docked vesicle outer diameter | 43.9 ± 5.3 nm (SD) | [Radhakrishnan et al. 2021, PNAS](https://pmc.ncbi.nlm.nih.gov/articles/PMC7865176) | opened; spherical 3D classes only |
| Lipid bilayer thickness | about 5 nm | same | opened |
| Primed vesicle to membrane, gap between bilayers | 6 nm or less (75% of side views) | same | opened |
| Tethered vesicle gap | 8 to 20 nm (25%) | same | opened |
| Two vesicle populations near the active zone | diameters centred at about 29 and 41 nm, **rat** hippocampal synapses | Tao et al. 2025, Science 390:eads7954, [PubMed 41100620](https://pubmed.ncbi.nlm.nih.gov/41100620/) | abstract as quoted by a search engine (16 Dec); one agent could not see it on the page, so open before quoting |
| Analysis window used in past studies | within 250 nm of the active zone | [CryoVesNet, JCB 2025](https://rupress.org/jcb/article/224/1/e202402169/277040) | opened |

Our tomograms are mouse hippocampus (see section 3). Converting needs the voxel size, which our files do not carry
(`2026-12-15-vesicle-first-numbers.md`). If it is the source paper's 15.84 Å, a 44 nm vesicle is about 28 px across and a
bilayer about 3 px.

**Lamella (cryo-FIB)**, all from [Zachs et al. 2020, eLife](https://pmc.ncbi.nlm.nih.gov/articles/PMC7082125), opened:
final target 100 to 250 nm; measured final 117 to 379 nm (mean 243 automated, 258 manual); about 500 nm after rough
milling; milling steps designed at 2 µm, 1 µm, 500 nm, 300 nm. The platinum layer thickness is not reported (gas injection
for 45 s). Waffle method protocol (Klykov et al. 2022, Bio-protocol, [PMC9795037](https://pmc.ncbi.nlm.nih.gov/articles/PMC9795037),
opened 16 Dec): target 100 to 200 nm, about 12 µm wide, 15 to 20 µm long (a figure caption there says 10 µm long).

**Placenta** (found 16 Dec; "opened" means the agent read the page). Our files carry no voxel size, so only the
unitless rows can be checked against a mask today.

| Quantity | Value | Source | Sure |
|---|---|---|---|
| Tissue share of the imaged block | 0.64 and 0.65 (two specimens; 0.67 ± 0.04 by 2D stereology) | [Tun et al. 2021, J R Soc Interface](https://pmc.ncbi.nlm.nih.gov/articles/PMC8169212), synchrotron micro-CT, block about 1.2 mm a side | opened |
| Surface per volume of tissue block | 0.045 µm⁻¹ by micro-CT; 0.028 ± 0.006 µm⁻¹ (0.017 to 0.037) by 2D stereology | same, Table 1 | opened |
| Pixel size in that study | 0.81 µm | same | opened |
| Fetal vessel diameter, whole segmented network | median 6.8 µm (quartiles 6.2 to 8.6) | same | opened |
| Terminal villus diameter | 57.6 ± 5.2 µm (healthy; 66.9 ± 8.6 with gestational diabetes) | [Ni et al. 2023, Bioeng Transl Med](https://pmc.ncbi.nlm.nih.gov/articles/PMC9842035), optical coherence tomography of fresh villi | opened; term not confirmed |
| Terminal villus calibre, textbook range | 40 to 100 µm | [Mayhew 2009 review, J Anat](https://pmc.ncbi.nlm.nih.gov/articles/PMC2714641) | opened; cited there, not measured |
| Total villous surface at term | more than 10 m² | same | opened; cited there |

- **The earlier "villi 65%, intervillous space 35%" line is only Tun's tissue share of a small block.** No source reports 35%
  for the space; Mayhew's term figures use the whole placenta as the denominator and do not give that split.
- **Our WL011 label is 85% of the volume, well above 0.65.** So either the label is more than villous tissue or the block
  is denser than Tun's. A tissue-share rule would flag the true answer, so do not build one until the organisers say what
  the label is and give the voxel size (asked under "Open questions" in `AGENTS.md`).
- **Still not found:** diameters of intermediate and stem villi, human capillary diameter at term, the gestation of Tun's
  specimens. Likeliest sources, not opened: Jackson, Mayhew and Boyd 1992 (Placenta 13:357), Mayhew 2003 (Image Anal Stereol 22:49).

## 2. Related work: who already judges masks without a true answer

| Field | Closest work | Judges masks without truth? |
|---|---|---|
| Lamella | AutoLamella / OpenFIBSEM (active-learning retraining); Glen et al. 2026 "Adaptive Milling: imaging feedback-driven automated fabrication of consistently thin cryo-lamellae", bioRxiv (segmentation drives a stop or continue rule; [DOI 10.64898/2026.09.20.752565](https://doi.org/10.64898/2026.09.20.752565), checked on the bioRxiv page 16 Dec, posted 22 Sep 2026); SerialFIB, Berger et al. 2020 | No: they control the milling, and their segmentation is trained with labels |
| Vesicles | CryoVesNet (flags outlier vesicles by radius, membrane thickness and brightness with a Mahalanobis distance); MemBrain v2; SynapseNet | Partly (CryoVesNet's outlier flags). None reports a measured quality score |
| Placenta | Tun et al. 2021 (synchrotron micro-CT U-Net, [PMC8169212](https://pmc.ncbi.nlm.nih.gov/articles/PMC8169212)); PlaNet-S (MRI) | No placenta quality check found in two searches |
| General medical | Reverse Classification Accuracy (Valindria 2017, [arXiv 1702.03407](https://arxiv.org/abs/1702.03407)); Robinson et al. 2019 UK Biobank ([arXiv 1901.09351](https://arxiv.org/abs/1901.09351)); Zenk et al. 2025 failure-detection benchmark ([arXiv 2406.03323](https://arxiv.org/abs/2406.03323)): agreement between ensemble members works best; EvanySeg 2024; ConfIC-RCA 2025 | Yes, one mask per case, medical images only; RCA needs a labelled reference set |

**Citations checked on 16 Dec** (abstract or HTML page opened by an agent):
- **Zenk:** pairwise Dice between ensemble members did best ("performs best across the board"), scored by the area under
  the risk-coverage curve. It gives one score per case; it does not choose among candidates. The abstract says five 3D
  datasets, the paper lists six.
  _Slack #b4, 16 Dec: Giorgia found it again with Valency and suggests this line for the write-up: "consistent with Zenk et al. (2025), agreement
  between candidates was the most reliable signal." Say it for 3D with several masks only: on lamella agreement is at luck (shared model mistakes,
  Zenk's own "silent failure"), and with two or three masks it weakens sharply (`docs/notes/2026-12-16-fred-lamella-failures.md`, "Proposal").
  The arXiv page (2406.03323) names no journal; "Medical Image Analysis 2025" is from Giorgia's search, not checked here `[?]` Giorgia._
- **EvanySeg:** judges Segment Anything outputs on medical images; lists "selecting the best segmentation prediction for
  each test sample" as a use. No microscopy.
- **Robinson 2019:** "95% classification accuracy on 4,800 scans" is right, for sorting low from high quality. The size of
  the labelled reference set in Valindria 2017 could not be read.
- **CryoVesNet:** outliers by Mahalanobis distance on radius, membrane thickness, membrane brightness and lumen brightness;
  flagged vesicles are refined or removed. No quality score without truth was seen (first 100,000 characters read).
- **SegAE** (vision-language judge of label quality, 142 anatomical structures) and **ConfIC-RCA**
  ([arXiv 2503.04522](https://arxiv.org/abs/2503.04522), reverse classification accuracy without training per mask, plus
  conformal ranges): medical only.

**What is new in ours (wording to use; see section 5 for what it must not claim):** one system for three microscopy modalities;
ranking several candidate masks **per image or volume**; region flags plus a review queue; tested against truth on a held-out split. Our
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

## 5. Prior art we had missed (16 Dec search, 15 queries)

**Nothing found that scores or ranks masks without truth for cryo-ET, cryo-FIB lamella, volume electron microscopy or
synchrotron CT.** Nothing found on telling a human-corrected mask from model output. Closest work, best first:

| Work | What it does | How ours differs | Sure |
|---|---|---|---|
| **Sims et al. 2023, "SEG: Segmentation Evaluation in absence of Ground truth labels"** ([bioRxiv](https://www.biorxiv.org/content/10.1101/2023.02.23.529809), code `lstrgar/seg-eval`) | Builds a pseudo truth by majority vote over several segmentation methods and weights each method; used to choose a method for tissue microscopy images | It chooses a method for a dataset by agreement alone. We rank masks per case, and we show where agreement fails | search result checked by Claude; full text not opened |
| **Talks et al., "Unsupervised Source-Free Ranking of Biomedical Segmentation Models Under Distribution Shift"** ([arXiv 2503.00450](https://arxiv.org/abs/2503.00450), Kreshuk lab, listed as ECCV 2026; code `kreshuklab/model_ranking`) | Ranks models without labels by how stable their predictions stay when the input is perturbed; tested on nuclei, cells and mitochondria in light and electron microscopy | Ranks models per dataset and needs the model to rerun. We have masks only | abstract checked by Claude (the agent wrongly said it had no microscopy tests) |
| SegQC, Specktor-Fadida et al. ([arXiv 2411.07601](https://arxiv.org/abs/2411.07601), Medical Image Analysis 2025) | A network takes a scan and its mask and predicts a per-voxel error chance and a Dice estimate; fetal MRI, including placenta | One mask per case, trained with labels, MRI | abstract checked by Claude |
| VessQC, Püttmann et al. ([arXiv 2511.22236](https://arxiv.org/abs/2511.22236)) | A napari tool that points a reviewer at likely errors in 3D light-sheet vessel masks, from the model's uncertainty map | Needs the model's uncertainty; one mask | opened by agent |
| TomoScore, Tan et al. ([bioRxiv 10.1101/2024.11.06.622356](https://www.biorxiv.org/content/10.1101/2024.11.06.622356), PubMed 40343344) | Scores the quality of a cryo-ET tomogram slice by slice, trained on 58,527 human-rated slices | Scores the image, not the mask. A possible "is this image too poor to judge" input | search result checked by Claude |
| Connectomics proofreading: Autoproof ([arXiv 2509.26585](https://arxiv.org/abs/2509.26585)); "Rethinking Connectome Proofreading" ([arXiv 2612.10489](https://arxiv.org/abs/2612.10489)) | Find merge and split errors in one electron microscopy reconstruction; the first is trained on proofreading decisions, the second uses a vision-language agent | Error sites in one reconstruction, with truth for training or testing | opened by agent |
| Gupta and Singla, cross-model agreement for polyp masks ([arXiv 2609.10495](https://arxiv.org/abs/2609.10495)) | Scores one mask by its Dice with a second, independently trained model (AUROC 0.92 to 0.96) | The same idea as our own-model reference for one 3D mask (day run, E3), in endoscopy | opened by agent |

**So the related-work slide must not say "nobody ranks segmentations without truth in microscopy".** Say: others choose a
method or model for a whole dataset (Sims, Talks); we judge each mask, case by case, point at the place, and say when
agreement cannot be trusted.

## 6. Do published results agree with what our runs found? (16 Dec)

Our findings are in the report at the top of `2026-12-15-overnight-plan.md` and the brief in `2026-12-16-day-run-ml-checks.md`.

| Our finding | Published | Sure |
|---|---|---|
| Agreement is the best signal with several masks, and fails when the models share a mistake (lamella) | **Agrees.** Zenk 2025: pairwise Dice between ensemble members wins, and "the ensemble is overconfident in this case, as the ensemble members agree on the wrongly segmented region", a failure they call silent. Kofler et al. 2021 ([PMC8757043](https://pmc.ncbi.nlm.nih.gov/articles/PMC8757043)): disagreement with the fused mask tracks quality (r = -0.72, 68 brain cases) | opened by agent |
| One mask: a reference from our own trained models is the best check on 3D | **Agrees in kind.** Gupta and Singla (above) | opened by agent |
| One mask: a network that reads image and mask and predicts quality is no better than simple checks | **Agrees.** Zenk: quality regression and feature-based detectors lose to pairwise Dice. Joham et al. ([arXiv 2611.30582](https://arxiv.org/abs/2611.30582), MICCAI 2026 workshop): simple feature-distance scores are "competitive with" reverse classification accuracy and ensembles | opened by agent |
| Reverse classification accuracy is dead on lamella (0.47 to 0.53) | **Published results are for a coarser job:** sorting failed from good masks (Robinson 2019), not telling 0.93 from 0.96. Not a contradiction, so no retest | opened by agent |
| SAM2 and micro-sam as a reference mask: no use on the given masks | Nothing found that tests this | |
| An image router never beat one fixed recipe | Nothing found that routes between quality checks | |
| A plain average is as good as any structured combination | **Agrees** (Zenk: simple aggregation is hard to beat). Nothing found on whether disagreement between kinds of evidence marks a bad mask | opened by agent |
| About 10% bad among accepted costs 25 to 40% sent to review | Nothing found that reports this trade-off for segmentation, so the number is ours to state. Luo and Zhou ([arXiv 2504.07611](https://arxiv.org/abs/2504.07611)) warn that an average guarantee can hide a bad tail of images, which is why we count per sequence | opened by agent |

**What to take from it** (the follow-ups worth running are queued in `shared/test-queue/`, 16 Dec):
- **Nothing here is a reason to change the judge.** No published method was found that we have not tried and that fits masks-only input.
- **One scoring point, already met:** Joham et al. say pooling all cases into one ranking "rewards ordering sites by
  difficulty". We order inside a case and count each sequence or volume once.
- **One cheap extra for the write-up:** a risk-coverage curve (share accepted against error among accepted), the figure
  Zenk and others use, from numbers we already have.
- **Looked at and not worth a day:** ConfIC-RCA (still reverse classification accuracy, and still needs labelled
  references); nnQC ([arXiv 2511.09588](https://arxiv.org/abs/2511.09588), a diffusion model of good masks, needs many
  good masks); pixel-level conformal masks (need the model's soft output, which we do not have).

## 7. What each part of judge v7 rests on (for the write-up)

_Added 17 Dec 2026, Yoel with Claude. Read from `shared/app/mask_inbox/judge/v7/` and matched to the sources in `shared/explorer/web/techniques.json`. Status: the matching is Claude's; `[?]` Will and Giorgia: check it before it is cited._

**The ideas are published. How we combine them and where we set the limits is ours, and rests on our own tests.** The survey of 40 techniques was written before the sweeps of 15 Dec. Which ones we kept was decided by testing, not by the papers.

| Part of v7 | Published idea it builds on | What is ours, with no paper behind it |
|---|---|---|
| Vesicles, 6 or more masks: compared with a weighted vote of the others | STAPLE, [Warfield et al. 2004](https://doi.org/10.1109/TMI.2004.828354). A direct use of the method | Leaving the judged mask out of its own vote, the cap on empty background, 6 as the switch |
| 3 to 5 vesicle masks: middle overlap with the others | Agreement without truth, [Bouix et al. 2007](https://doi.org/10.1016/j.neuroimage.2007.04.031); Zenk et al. 2025 (section 6) | Using the median |
| Image fit (which lamella mask comes first) | Judging a mask by how uniform and distinct its regions are, [Zhang et al. 2008](https://doi.org/10.1016/j.cviu.2007.08.003); rebuilding the image from the mask, [Xia et al. 2020](https://arxiv.org/abs/2003.08440) | Learning each material only where all masks agree, and scoring only where they differ |
| Borders lie on edges of the image | Zhang et al. 2008 | |
| One piece, no holes that are not cracks, loose pieces | Rules from anatomy, [Painchaud et al. 2020](https://arxiv.org/abs/2006.08825); counting pieces and holes, [Clough et al. 2019](https://arxiv.org/abs/1910.01877) | The rules for a lamella, and the 0.1% limit |
| Placenta: masks that fit the image count for more, one third of the votes is enough | Weighted votes, as STAPLE | **The weights and the one third. Checked on 2 labelled volumes only: the thinnest part** |
| Accept, ask, send back | Selective prediction, measured as in Zenk et al. 2025 | The limits, set on our own images. They do not hold for masks from new models |

**How we tested, for the methods section:** frames of one milling sequence never sit on both sides of a split; the order of the masks is shuffled for each image; ranges are counted per sequence; four independent
checks recomputed the early findings from the raw data (`2026-12-15-findings-audit.md`); 37 lamella images were scored once, after the judge was final (`2026-12-17-lamella-holdout-locked.md`, with its caveats).
