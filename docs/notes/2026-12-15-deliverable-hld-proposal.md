# Proposal: QC and triage system for microscopy segmentations

_2026-12-15, Yoel. Sources: challenge 1.8 brief (`2026-12-15-challenge-1.8-brief-and-data.md`), event rules (`2026-11-30-event-rules-judging-past-winners.md`), and day-1 dataset notes. Status: open proposal for team discussion, not a team decision. Written under ASD-STE100 rules (`github.com/danyuchn/asd-ste100-skill`). To comment line by line, use the Claude doc copy at https://claude.ai/artifact/6kg9vYageerfzeY34NeX9T (ask Yoel for access). This note stays the source of truth, and agreed comments go back into it._

This proposal defines one quality-control (QC) and triage system for all three datasets. The team uses it to agree on product direction before work starts.

## 1. What we deliver

The hackathon deadline is 17 Dec at 23:59 US Eastern (18 Dec at 04:59 UK). We submit three items:

1. An open-source GitHub repository with a runnable tool and a fast demo mode.
2. A two-minute video that shows the system on real data.
3. A one-to-two-page summary (Google Docs preferred) with measured results and honest limits.

The challenge 1.8 brief requires four technical outputs without ground truth:

1. A quality score for each candidate mask.
2. A ranking of all candidates for each image or volume.
3. A spatial error map that marks likely wrong regions.
4. A review queue that prioritizes cases and regions for an expert.

RFI withholds 169 unseen lamella images to test solutions. Our tool must score unseen images with zero leakage.

## 2. Proposed product

```mermaid
flowchart TD
  case["One case: a raw image or volume and its candidate masks"] --> pillars
  sweep["Technique sweep (Will): scores the techniques we found"] -. picks the techniques each pillar uses .-> pillars
  subgraph pillars["Three evidence pillars"]
    fit["Image fit"]
    physics["Domain physics"]
    dis["De-duplicated disagreement"]
  end
  pillars -- a readable score from each pillar --> outputs
  subgraph outputs["Four outputs in one shared format"]
    score["Quality score"]
    rank["Ranking"]
    map["Error map"]
    queue["Review queue: Accept, Review or Reject"]
  end
  outputs --> cli["Command-line tool"]
  outputs --> dash["Triage dashboard"]
  queue --> expert["Expert checks the Review cases, marked regions first"]
```

We build one label-free QC system with one shared output format and two interfaces:

- **Command-line tool (`shared/`):** The CLI reads any dataset folder. It writes scores, rankings, error maps, and a review queue. A demo mode runs on small samples so judges test the tool without a 17 GB download.
- **Interactive triage dashboard (`shared/explorer/` at `seg-explorer.vercel.app`):** The web app runs in a browser. It shows ranked candidates, pillar scores, error maps, and an Accept, Review, or Reject queue.

Every dataset flows through three independent evidence pillars:

1. **Image fit (shared across all three datasets):** This pillar checks whether each mask matches local brightness, contrast, and edges in the raw image.
2. **Domain physics (one small rule set per dataset):** This pillar checks expected shape and structure for lamella, vesicles, and placenta.
3. **De-duplicated disagreement (attention signal, not a blind vote):** This pillar removes duplicate masks first. It then marks disputed regions and flags cases where consensus contradicts image fit or physics.

**Technique selection:** Will plans a sweep that scores the techniques we found side by side (`2026-12-15-label-free-evaluation-techniques.md`). Each pillar uses the techniques that score best in that sweep. When two techniques score close, we keep the simpler one (D4). The sweep design stays outside this document.

**Triage decision:** The system sorts every case into Accept (used without review), Review (goes to the expert queue), or Reject (not used). The expert sees only the Review cases and starts at the marked regions. A Reject can also tell a microscope to acquire the data again. That is a possible use, not part of our build. The one-line meanings of Accept and Reject are a first proposal.

## 3. Product and direction decisions

Each item below states the proposed choice, the reason, and the rejected option.

### D1. Build one unified system instead of three separate scripts

- **Why:** Judges score entries across all 62 challenges on domain knowledge and generality (`2026-11-30-event-rules-judging-past-winners.md`). One shared pipeline tells a clear story in a two-minute video.
- **Rejected:** Three separate scripts with different score formats and no shared interface.

### D2. Center the product on the expert review queue, not only slot selection

- **Why:** Past winners closed a loop from measurement to action (`2026-11-30-event-rules-judging-past-winners.md`). One organiser hopes for more instrument automation this year, so the decision that our tool drives matters. On lamella, candidates match on over 99% of pixels. Slot selection alone misses three of the four brief outputs (`2026-12-15-lamella-first-numbers.md`).
- **Rejected:** Focus only on four-way slot classification for lamella.

### D3. Combine three independent pillars instead of candidate voting alone

- **Why:** Real lamella models share errors. Pixel agreement drops to 24.3% by cluster, which equals chance (`2026-12-15-lamella-first-numbers.md`). On vesicles and placenta, agreement looks high because candidates look synthetically damaged and include duplicate files (`2026-12-15-vesicle-first-numbers.md`, `2026-12-15-placenta-first-look.md`). Will's zero-shot image-fit check already reaches 64.5% on lamella (`2026-12-15-lamella-texture-check.md`).
- **Rejected:** Pure ensemble voting or STAPLE as the primary scorer.

### D4. Keep every score readable instead of an opaque neural model

- **Why:** Organisers state that simpler solutions with domain knowledge score higher than black boxes (`2026-11-30-event-rules-judging-past-winners.md`). Microscopists need to see why a mask ranks low. If we use our GPU workstation or Google Colab, we add frozen visual features to the same readable image-fit pillar.
- **Rejected:** An end-to-end neural classifier trained only on 132 lamella images.

### D5. Extend `seg-explorer.vercel.app` as the live demo UI

- **Why:** Our deployed static site already renders 2D and 3D slices on laptops and phones. A new triage tab delivers a live judge demo and clean video visuals with low effort.
- **Rejected:** A new standalone Streamlit app.

### D6. Test 2D on held-out clusters and 3D on controlled mask damage

- **Why:** Lamella gives 132 development images across 42 clusters and 37 locked holdout images (`shared/splits/README.md`). Vesicles (5 answers) and placenta (2 answers) contain too few cases for tuning. Controlled damage on those 7 true masks lets us check 3D error detectors without tuning on the provided candidates.
- **Rejected:** Tune on all 169 lamella images or on the 7 labelled 3D volumes.

### D7. Skip a chatbot interface and skip PaperOrchestra for the hackathon summary

- **Why:** About 15 entries in 2025 used LLM assistants, and only one won a side prize (`2026-11-30-event-rules-judging-past-winners.md`). For the summary, `google-research/paper-orchestra` generates full CVPR or ICLR LaTeX manuscripts. That pipeline adds setup cost and does not fit a one-to-two-page Google Doc. We keep PaperOrchestra only for a post-hackathon 2027 paper. We borrow only its judge-critique prompt to review our draft summary.
- **Rejected:** An LLM chat wrapper or an automated LaTeX pipeline during the hackathon.

## 4. How we measure success

- **Lamella (132 dev folds, then one locked check on 37 holdout):** We measure top-1 proofread hit rate by image and by cluster. We also measure mean rank, pillar ablation, and errors caught at 5%, 10%, and 20% review budget.
- **Vesicles and placenta:** We run a spot check of rank correlation on the 5 and 2 labelled volumes. We measure recovery rate on controlled mask damage. We also list real anomaly flags across all 67 unlabelled volumes, such as placenta duplicates and `WL006`/`WL007` coverage collapse.
- **Optional prize upside:** We can use Valency MCP to cite the domain literature behind our physical rules. That work qualifies the project for the Valency prize (`2026-11-30-event-rules-judging-past-winners.md`).

## 5. Open questions for team discussion

1. Do all four teammates accept the unified three-pillar and triage-queue direction?
2. Should we weight all three datasets equally, or focus first on lamella and prove generality on the two 3D sets?
3. How do we split four tracks (lamella core, vesicles 3D, placenta 3D, and shared CLI, UI, and submission)?
4. We have Anthropic API credits (Yoel, 15 Dec). Should we use them to test a vision model on large (20 px or more) lamella dispute patches (`2026-12-15-lamella-disagreement-patches.md`)?
5. Who registers the team for Valency MCP today? The team already has Anthropic API credits.
