# The agreed design: QC and triage system for microscopy segmentations

_2026-12-15, Yoel. Sources: challenge 1.8 brief (`2026-12-15-challenge-1.8-brief-and-data.md`), event rules (`2026-11-30-event-rules-judging-past-winners.md`), day-1 dataset notes, and the team calls of 15 Dec (16:16 and 17:04 UK). Status: direction agreed by all four on those calls (`docs/decisions.md`). The content of the three pillars and the triage thresholds are still open. Written under ASD-STE100 rules (`github.com/danyuchn/asd-ste100-skill`). The Claude doc copy with the comments is at https://claude.ai/artifact/6kg9vYageerfzeY34NeX9T (ask Yoel for access). This note is the source of truth._

This note defines one quality-control (QC) and triage system for all three datasets. What the team said on the calls, what the data says against it, and the experiments to run are in `2026-12-15-team-call-outcomes.md`.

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

- **Command-line tool (its own folder in `shared/`, name not fixed):** The CLI reads any dataset folder. It writes scores, rankings, error maps, and a review queue. A demo mode runs on small samples so judges test the tool without a 17 GB download.
- **Interactive triage dashboard (a standalone website, not the Explorer):** The web app runs in a browser. It shows ranked candidates, pillar scores, error maps, and an Accept, Review, or Reject queue.

How the parts around the pillars fit together (proposal): `2026-12-15-product-system-design.md`.

Every dataset flows through three independent evidence pillars:

1. **Image fit (shared across all three datasets):** This pillar checks whether each mask matches local brightness, contrast, and edges in the raw image.
2. **Domain physics (one small rule set per dataset):** This pillar checks expected shape and structure for lamella, vesicles, and placenta.
3. **De-duplicated disagreement (attention signal, not a blind vote):** This pillar removes duplicate masks first. It then marks disputed regions and flags cases where consensus contradicts image fit or physics.

### What a technique is, and how it fits in a pillar

_Added 15 Dec (Yoel with Claude)._ A **technique** is a small calculation. It takes a mask, and sometimes the raw image or the other masks. It gives back one number: how good this mask looks. Other notes call it a "signal" or a "grader". A **pillar** is a group of techniques that ask the same question. The table gives the techniques tested so far, with the result on the cases that have answers.

| Pillar | The question | Needs | Techniques tested |
|---|---|---|---|
| Image fit | Does the mask match the picture? | Mask and image. Our best lamella version also needs the other masks | Lamella: brightness and contrast match (58% top-1, chance 25%). Vesicles: overlap with dark membranes (0.30). Placenta: brightness step at the border (weak, not consistent) |
| Domain physics | Does the mask look like the real object? | Mask only | Lamella: smooth border (46% top-1), few pieces (33%). Vesicles: constant membrane thickness (0.42 to 0.44). Placenta: none works yet |
| Disagreement | Do the other masks say the same? | Two or more masks | Lamella: matching pixels (30% top-1). Vesicles: median overlap with the others (0.89). Placenta: overlap with "3 or more of the others" (0.99 and 0.96) |

The numbers without "top-1" are rank correlations with the true order (1 is perfect, 0 is no better than chance). The 3D numbers come from 5 and 2 volumes.

**Example on one real image** (`img_0096`, picked because it is clear, so it is not proof that the techniques work): `workspaces/yoel/technique-example/techniques_img0096.png`. Model 2 paints lamella over a bright area above the slab. Image fit and the piece count both rate it worst. Agreement does too, but it puts the human-corrected mask third of four, because the three good masks are almost the same.

**From techniques to one score:** put each technique on the same scale (how far is this mask above or below the average mask for this case), then add them. Lamella image fit plus border smoothness, added this way, gives 61% top-1 with no training. This ranks the masks of one case. Accept and Reject need a score that means the same thing across cases, which we have for lamella only so far (`workspaces/yoel/pillar-combos/README.md`; the 3D gap is in `2026-12-15-overnight-plan.md`).

**From techniques to the error map:** some techniques can also give a number for each pixel or object. The places with bad numbers are the regions that the expert sees first.

**Input rules (agreed on the 15 Dec call):**

- The tool must work when the user gives only one segmentation. With one mask, it skips the comparison step. With several masks, it also compares them.
- A 3D volume gets one score per candidate, not one score per slice. The tool flags suspect regions anywhere in the volume.
- 3D uses the same rules as 2D plus a small extra set, for example continuity between slices.
- We share as many rules as possible across datasets. A dataset gets its own rule only when the rule cannot be shared.

**Technique selection:** Will's sweep scores the techniques we found side by side (results: `2026-12-15-lamella-signal-sweep.md`, `2026-12-15-vesicle-signal-sweep.md`, `2026-12-15-placenta-signal-sweep.md`). Each pillar uses the techniques that score best in that sweep. When two techniques score close, we keep the simpler one (D4). The sweep design stays outside this document.

_Added 15 Dec (Will with Claude):_ techniques can feed each other across pillars (our best lamella technique uses the
other masks to teach image fit). Pillars are what the tool shows, not walls: `2026-12-15-pillars-and-chains.md`
(proposal, not agreed).

### Simple first: how a technique earns its place

_Added 15 Dec (Yoel with Claude)._ An organiser said: "The simpler solution with strong domain knowledge would generally be valued higher." The rubric itself is not published (`2026-11-30-event-rules-judging-past-winners.md`).

**What the team said on the 15 Dec calls:**

- Use as few rules as possible. Use experiments to find the smallest set that works.
- Rules must be transparent and give the same answer each time, like lint rules in a code base.
- Choose rules because we understand the problem, not by brute force.
- Share rules across datasets where we can. Merge techniques that do the same job.
- Give each score with its reason.

**The data agrees so far:**

| Simple | Complex |
|---|---|
| Lamella, find the corrected mask: one image-fit rule, 60.6% | Logistic regression on 32 signals with separate 16-bit weights, 64.4%. The gain is about one standard error (4 points) |
| Lamella, spot a bad mask: agreement alone, 0.93 AUROC | Best set of up to three rules, 0.94 |
| Lamella, spot a bad mask from one mask: count the pieces, 0.88 AUROC | Best set of up to three physics rules, 0.89 |
| Vesicles: median overlap with the others, 0.89 | CNN, 0.34 |
| Placenta: overlap with the "3 or more of the others" area, 0.99 and 0.96 | STAPLE, 0.55 and 0.35. CNN, 0.89 and 0.80 |

**Which rules can be shared, from the results so far:**

- **Agreement: yes.** "Typical overlap with the other masks" works on all three: lamella 0.93 AUROC for bad masks (measured as matching pixels), vesicles 0.89, placenta 0.89 and 0.79 (rank correlation, median Dice). The "3 or more of the others" vote is better on placenta, but that is 2 volumes. Track 2 in `2026-12-15-overnight-plan.md` tests one shared rule.
- **Image fit: the question only.** The brightness and contrast match works on lamella. No image-fit rule is reliable on both 3D datasets.
- **Physics: the form only.** Counting pieces works on lamella and fails on placenta (-0.07 and -0.29). Suggestion: one shared rule form, "measure a property and compare it with what the real object should have", with a different property for each dataset (lamella: one piece; vesicles: even membrane thickness; placenta: none found yet).

**Suggested test for a technique (not agreed):**

1. We can explain it in one sentence that a microscopist accepts.
2. It beats the simpler option on held-out images by more than the noise. If not, the simpler one stays.
3. It gives a reason that the expert can see in the image.
4. At most two techniques per pillar per dataset.

**Watch out:** agreement is simple and strong, but it contains no domain knowledge. The physics rules carry that part of the rubric, so they must be visible in the tool, the video and the summary.

**Triage decision:** Each candidate gets a score and a rank. Each case (one image or volume) gets one outcome:

- **Accept:** the best candidate is good enough. Use it without review.
- **Review:** the system is not sure. An expert looks, and starts at the marked regions.
- **Reject:** no candidate is good enough. Send the case back, for example to acquire the image again. Sending it back is a possible use, not part of our build.

The thresholds between the three outcomes are not set.

## 3. Product and direction decisions

All seven were approved on the 15 Dec call. Each item below states the choice, the reason, and the rejected option.

### D1. Build one unified system instead of three separate scripts

- **Why:** Judges score entries across all 62 challenges on domain knowledge and generality (`2026-11-30-event-rules-judging-past-winners.md`). One shared pipeline tells a clear story in a two-minute video.
- **Rejected:** Three separate scripts with different score formats and no shared interface.

### D2. Center the product on the expert review queue, not only slot selection

- **Why:** Past winners closed a loop from measurement to action (`2026-11-30-event-rules-judging-past-winners.md`). One organiser hopes for more instrument automation this year, so the decision that our tool drives matters. On lamella, candidates match on over 99% of pixels. Slot selection alone misses three of the four brief outputs (`2026-12-15-lamella-first-numbers.md`).
- **Rejected:** Focus only on four-way slot classification for lamella.

### D3. Combine three independent pillars instead of candidate voting alone

- **Why:** Real lamella models share errors. Pixel agreement drops to 24.3% by cluster, which equals chance (`2026-12-15-lamella-first-numbers.md`). On vesicles and placenta, agreement looks high because candidates look synthetically damaged and include duplicate files (`2026-12-15-vesicle-first-numbers.md`, `2026-12-15-placenta-first-look.md`). Will's image-fit check finds the proofread lamella label in about 59% of dev images, against 25% by chance (`2026-12-15-lamella-signal-sweep.md`).
- **Caution (added after the sweeps):** on the 7 labelled 3D volumes, agreement between candidates is the best ranking signal by far, and image fit and shape rules are weak. The pillars do not carry equal weight on every dataset.
- **Rejected:** Pure ensemble voting or STAPLE as the primary scorer.

### D4. Keep every score readable instead of an opaque neural model

- **Why:** An organiser said that simpler solutions with strong domain knowledge would generally be valued higher (`2026-11-30-event-rules-judging-past-winners.md`). Microscopists need to see why a mask ranks low. Frozen visual features (DINOv2) were tested on lamella and scored below chance, so we do not use them.
- **Rejected:** An end-to-end neural classifier trained only on 132 lamella images.

### D5. Build a standalone triage page as the live demo UI

- **Why:** We set up the Explorer only to ramp up and learn the data. A dedicated page gives judges one focused demo and clean video visuals. It can reuse the Explorer's 2D and 3D slice rendering.
- **Rejected:** Adding a triage tab to the ramp-up Explorer.

### D6. Test 2D on held-out clusters and 3D on controlled mask damage

- **Why:** Lamella gives 132 development images across 42 clusters and 37 locked holdout images (`shared/splits/README.md`). Vesicles (5 answers) and placenta (2 answers) contain too few cases for tuning. Controlled damage on those 7 true masks lets us check 3D error detectors without tuning on the provided candidates.
- **Caution:** Compare results with and without damaged data, and keep the damaged data only if it helps on real candidates. In the first sweeps it did not transfer: signals that looked strong on damaged masks fell on the real candidates (`2026-12-15-vesicle-signal-sweep.md`).
- **Rejected:** Tune on all 169 lamella images or on the 7 labelled 3D volumes.

### D7. Skip a chatbot interface

- **Why:** About 15 entries in 2025 used LLM assistants, and only one won a side prize (`2026-11-30-event-rules-judging-past-winners.md`).
- **Rejected:** An LLM chat wrapper during the hackathon.

## 4. How we measure success

- **Lamella (132 dev folds, then one locked check on 37 holdout):** We measure top-1 proofread hit rate by image and by cluster. We also measure mean rank, pillar ablation, and errors caught at 5%, 10%, and 20% review budget.
- _Added 15 Dec (Will with Claude), suggestion:_ **headline the tool's jobs, not top-1.** Spotting bad masks (lamella
  AUROC 0.93, 0.89 from one mask) and errors caught per share reviewed (57% at 20%, random 18%) lead. Top-1 is reported
  as our harshest yardstick, with why: the masks differ by about 0.2% of pixels (`2026-12-15-lamella-signal-sweep.md`).
  3D numbers always carry their sample size and uncertainty.
- **Vesicles and placenta:** We run a spot check of rank correlation on the 5 and 2 labelled volumes. We measure recovery rate on controlled mask damage. We also list real anomaly flags across all 67 unlabelled volumes, such as placenta duplicates and `WL006`/`WL007` coverage collapse.
- **Valency prize:** We use Valency MCP for a real literature review that chooses and justifies the techniques and physical rules. We cite the papers in the summary and video (`2026-11-30-event-rules-judging-past-winners.md`).

## 5. The team's answers (15 Dec call)

1. **Accept the three-pillar and triage-queue direction?** Yes, all four. The team called the pillars "vague": what goes inside them is the main open work.
2. **Which dataset first?** Weight all three equally, so that the tool generalises.
3. **How do we split the work?** Yoel takes the UI and the CLI. Will, Fred and Giorgia plan the experiments. Everyone contributes to all parts.
4. **Use the Anthropic credits for a vision model on lamella dispute patches?** Only as a benchmark, at low priority.
5. **Who registers for Valency MCP?** Not clear from the call. See "Open questions" in `AGENTS.md`.
