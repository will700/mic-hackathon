# Overnight experiments, 15 to 16 Dec: everything we need to build the pillars

_2026-12-15 evening, Yoel with Claude, building on Will's draft (`workspaces/will/overnight-plan.md`). Status: **proposed,
waiting for Will's OK. Nothing has been run.** Written so that one Claude can run it alone overnight. (W2) and similar are item numbers in Will's draft, which describes those
techniques in more detail._

By 09:00 we want proof of which techniques work on masks and images they have never seen, not just a table of which ones
win on our own candidates.

## For the Claude running this

**To start (Will):** open Claude in a fresh worktree on the workstation, in a permission mode that will not stop to ask,
and say: *"Read `docs/notes/2026-12-15-overnight-plan.md` and run it until 08:30. Work on your own; nobody is awake."*
Stay until the safety check below has passed. To stop it: `touch data/_work/overnight/STOP`.

You run this night by yourself: plan the order, write the code, run experiments, judge the results and choose the next
experiment from what you learned. The tracks below are the starting point, not a fixed list. Add, drop or reorder as
results come in, and do not stop because the list is done or something failed. Never wait for an answer; choose and write
down why.

**Aim:** the best possible scoring of masks and images the rules have **never seen**, with few, fast rules that a
microscopist can follow.

**Work in a closed loop:**

1. Build one scorer first. Check that random scores give chance, true quality gives a perfect score, and it reproduces
   known results (agreement among the three lamella models, AUROC 0.93; vesicle median overlap, Spearman 0.89). Have a
   subagent look for leaks. Then freeze it. Never change it to make a result look better.
2. Score what we already have. That is the baseline.
3. Change one thing, score it, and **keep it only if** it improves on unseen data by more than the noise, or does as well
   with fewer rules or in less time. Otherwise undo it. Regularly try *removing* rules.
4. Put the effort where the table of pillar, dataset and one or several masks is weakest. Follow up on what works: other
   datasets, worse images, what it misses. Look at real failures before fixing a technique, and drop it after two tries.
5. Hold back part of every dataset that the loop never sees, and check the best version on it a few times in the night. If
   the gain disappears there, go back to the simpler version.

**Do not break the machine.** It ran out of memory twice on 15 Dec (`2026-12-15-workstation-memory-safety.md`).

- Start anything heavy (GPU, over 4 GB of memory, or over 2 minutes) with `shared/overnight/launch`. It caps memory and
  time, and refuses a job that would leave the machine short. If it refuses, make the job smaller. Do not work around it.
- **Safety check, before anything else:** `launch --status` looks right, `launch -n too-big -m 500 -t 1 -- true` is refused,
  and a job capped at 2 GB that tries to use 4 GB is killed while your session survives. If not, run nothing heavy.
- Measure one worker's memory before starting many. Cache per case, so a killed job resumes.
- While you only have jobs to wait for, run `launch --wait` as a background command. It returns when a job ends, or after
  25 minutes, so your session never sits idle for good.
- Check free disk before downloads, and delete only files you made tonight.

**Lines not to cross:** no lamella holdout, no Zenodo 21804785, no paid APIs, no Slack or email, no `sudo`, no force push,
and do not stop processes you did not start. Score the labelled 3D volumes once, at the end, with the final shortlist.

**Keep a trail** in `workspaces/will/overnight/`: `results.tsv`, one row per experiment including failures (what, why,
score, time taken, kept or not), and `STATE.md`, with what is done, running and next, good enough for a new session to take
over. Push at least every 30 minutes.

**By 08:30,** put a one-page report at the top of this file and push it: what failed first, then the best rules per dataset
with one mask and with several, baseline against final on the held-back data, what carries over and what does not, and
the decisions we need to make, each with a suggestion.

## Why the plan grew

**Our 3D masks are probably not real model output.** They look like the true answer with deliberate damage: 30 of the 40
labelled vesicle masks only remove parts or only add parts, exactly. Their mistakes cancel in a vote, which real models'
mistakes do not (`2026-12-15-3d-agreement-as-stand-in.md`). So agreement's 0.89 to 0.99 on 3D may not carry over to real
users, and we have no 3D test that would tell us. Track 1 builds one.

## What we need on the table at 09:00

| # | We need | It decides | Track |
|---|---|---|---|
| 1 | Masks with **real model mistakes** and known answers, in 2D and 3D | Whether any other result can be trusted | 1 |
| 2 | Every technique scored on every dataset, with one mask and with several | What can go in each pillar | 2 |
| 3 | Which **kinds of mistake** each technique catches | Which techniques belong together | 3 |
| 4 | What happens on **unseen** models, image sequences, datasets and image quality | What generalises | 4 |
| 5 | The best way to turn three pillars into one score | The scoring formula | 5 |
| 6 | Predicted against true quality, and when to say "not sure" | Accept, review and reject lines | 5 |
| 7 | How much a mask improves when a person fixes what we flag | Whether the review queue is worth having | 6 |
| 8 | Physical facts with numbers and sources | The physics rules | 7 |
| 9 | Pictures of hits, misses and false alarms, and one page per technique | Our own judgement, the UI and the video | 8 |

**If the night runs short: 1, 2, 4 and 9.** A smaller set of techniques tested on real mistakes beats a large one tested
only on damaged copies.

## Scoring rules

- **Two jobs, reported separately:** ranking the masks of one case, and spotting a bad mask across cases. On lamella,
  finding the human-corrected mask is a third.
- **The human-corrected lamella mask is not a candidate,** except when the test is finding it. It is the truth, so it
  inflates agreement and makes a disagreement map unable to miss an error.
- **Count each milling sequence or volume once,** not only each image.
- **Error maps** are compared with random pixels near mask borders, not only with random pixels anywhere, and report their
  blind share: mistakes that all candidates make in the same place.
- **Search widely only where there is plenty of data:** lamella dev (nested folds), outside data, and the 60 unlabelled 3D
  volumes as a rough filter. The 5 and 2 labelled volumes are checked once, with a shortlist of at most three techniques
  per pillar. The lamella holdout stays shut until the team agrees to open it.
- **Simple first:** a technique or formula stays only if it beats the simpler one by more than the noise
  ("Simple first" in `2026-12-15-deliverable-hld-proposal.md`).

### Guarding against overfitting (Will, 15 Dec, suggested)

How much data we really have: lamella dev is 132 images but only 42 milling sequences (the best technique drops from
59% to 50% when each sequence counts once); 3D has 5 and 2 labelled volumes (one standard error on a rank correlation
is about 0.1). The trained 32-technique lamella mix already overfits: 64% overall, 8 to 15% on one fold. On top of the
rules above:

- **Headline numbers are per sequence or per volume,** with an error bar from resampling sequences, not images.
- **Every choice is made inside the folds:** which technique, which setting, which chain, which combiner. The score we
  report is the one on the fold that was left out of the choosing, never the best of many on the same data.
- **Count the tries.** Report how many techniques or settings were compared before the winner, so a reader can judge
  how lucky the winner may be.
- **Fixed rules over trained weights,** unless the trained one wins on every fold.
- **Select on real-model masks** (track 1) and outside data, not on our 3D candidates. Their mistakes cancel in a vote
  (`2026-12-15-3d-agreement-as-stand-in.md`), so tuning on them tunes to how they were made, not to real models.
- **Freeze the 3D shortlist in this note before** the labelled volumes are scored, and open the lamella holdout once,
  at the end.
- **Show uncertainty in the tool:** e.g. "0.89 (5 volumes, ±0.1)".

## One interface

Proposed, so that tonight's code becomes the product. Will to confirm before anyone builds on it.

```python
def technique(image, mask, others=None, spacing=None):
    # image, mask: 2D or 3D arrays. others: list of other masks, or None. spacing: pixel size per axis, or None.
    return {"value": float,      # the measurement, in its own unit
            "map": array_or_None,  # how suspicious each pixel is, higher = worse
            "reason": str}       # one sentence an expert can check in the image
```

It never sees a filename, slot letter, dataset name or the answer.

## Tracks

### Track 1. Masks with real model mistakes (GPU, start first)

1. **Lamella:** train about 8 segmentation models of different quality (few or many images, short or long training, two
   architectures) on four dev folds and predict the fifth. This gives many real masks per image from models we have not
   seen.
2. **Outside 3D data, for the wide search:** train on some volumes and predict others, the same way. Organisers welcome
   extra datasets (event note).

   | Data | Stands in for | Checked 15 Dec |
   |---|---|---|
   | [CryoVesNet training set, EMPIAR-12195](https://www.ebi.ac.uk/empiar/EMPIAR-12195/) | vesicles, cryo tomograms of rat synaptosomes | 8.9 GB with the raw tilt series |
   | [SynapseNet training data](https://zenodo.org/records/14330011) | vesicles, other microscopes | 5.5 GB, CC BY 4.0 |
   | [HiP-CT kidney vessels](https://pmc.ncbi.nlm.nih.gov/articles/PMC11549215/) | placenta: a branching tree in synchrotron CT | data download and licence not checked |
   | [MitoEM 2.0](https://zenodo.org/records/17635006) | a structure we did not design for | 17.5 GB, CC BY 4.0, eight parts of 0.3 to 10 GB |

3. **Our own 3D data, for the final check only:** train on four labelled tomograms and predict the fifth, and the same
   between the two labelled placenta volumes.

4. **Damaged copies, made to look like real mistakes.** Once steps 1 and 2 show what models really get wrong (how often, how
   big, where, shared or not), damage true masks the same way. Use them for what real mistakes cannot give us: plenty of
   very bad masks, one kind of mistake at a time, and small steps from good to bad. They answer "does the score fall when
   the mask gets worse?" and fill gaps in track 3.
   - **They do not pick winners.** The first damage we made did not look like real mistakes, and on vesicles it rated the
     CNN 0.95 and image fit 0.86, against 0.34 and 0.30 on the labelled volumes. Trust a damaged set only if it ranks
     techniques in about the same order as real model masks do, and report that check.
   - More copies of the same 7 volumes are not more evidence about new volumes.

- **First result to report:** how many mistakes the models share, and whether agreement still wins. If it does not, the
  3D plan for several masks changes.
- **Never** use Zenodo 21804785 or the model weights in it. Before using outside data, check that none of its images are
  ours. If one is, drop it. Do not look up answers for our own cases.

### Track 2. Technique library and wide screen (CPU)

Wrap the techniques we already have in the interface, merge near-duplicates, and run them all on everything. Then add:

| Pillar | New techniques |
|---|---|
| **Image fit** | Membrane profile: do the mask's edges sit on the dark band's edges? (W2). Texture inside against outside (the best placenta lead so far). Self-fit of the border, simple features first (W1). Border sits on a real edge, at several widths. Rebuild the picture from the mask and compare |
| **Physics** | Per-object size, thickness and roundness against an expected range (W5). Vesicles the mask leaves out (W12). Rougher between slices than within them (W11). Slab rules for lamella (W4). Loose pieces, holes, broken branches |
| **Disagreement** | Median overlap. Vote at one third of the others (W7). Both with near-copies merged. Disagreement weighted by image fit (W8). Spread between masks as a sign of a hard case (W14) |

Try several settings of each on the wide-search data and keep the setting that is stable, not the one with the top score.

### Track 3. Which mistakes does each technique catch? (CPU)

Sort real mistakes into kinds: missing object, extra object, border too thick, border too thin, two objects merged, one
object split, wrong class. Fill in technique × kind. Two techniques that catch the same kinds are one technique, so keep
the simpler. A kind that nothing catches is a gap to name in the write-up.

### Track 4. Does it generalise? (CPU, after the first masks from track 1)

| Test | Passes if |
|---|---|
| Leave one model out | it still works on masks from a model it was not tuned on |
| Leave one milling sequence or volume out | same, for images |
| **Leave one dataset out** | settings from the others work on the one left out |
| Change the image: noise, blur, contrast, brightness, resolution, 8 and 16 bit | the score barely moves for the same mask |
| 1, 2, 3 and more masks | it degrades slowly, and one-mask techniques take over below three |
| Most masks are wrong, or share a mistake | we know when agreement misleads |
| A good-looking mask in the wrong place: shifted, or taken from another image | image fit catches what physics cannot |

A technique that wins on one dataset and fails here is marked as belonging to that dataset only.

### Track 5. From pillars to one score (CPU, after tracks 2 and 4)

- **How to put techniques on one scale:** rank within the case, distance from a known physical range, or distance from
  what is normal across unlabelled images. Only the last two work with one mask.
- **How to combine pillars:** plain average, weakest pillar decides, or a small trained formula. Choose by the
  leave-one-dataset-out result, not by the best score at home.
- **Chaining (Will's idea, not agreed):** let one technique feed another where there is a reason, such as agreement between
  masks showing image fit what each class looks like. Design a few chains and test them against their best single member.
  Do not search free-form mixes: they overfit on our few labelled cases. Each pillar still reports its own score.
  The proposal with its evidence and chains to test: `2026-12-15-pillars-and-chains.md`.
- **Drop one pillar at a time,** with one mask and with several. Fred has the smallest set for finding the corrected mask
  (`workspaces/fred/smallest-set/`). Spotting bad masks continues in `workspaces/yoel/pillar-combos/`.
- **Is the number honest?** When we say 0.9, is it 0.9? Check on images left out, and find the point below which the tool
  should say "not sure, review". Use WL006, WL007 and WL016 as real examples of bad placenta masks.

### Track 6. Error maps and the review queue (CPU)

Combine the maps, flag regions, replace the flagged regions with the true answer, and measure how much the mask improves
at 5, 10 and 20% of the area reviewed. Compare with reviewing at random near borders. Include breaks between slices,
which the team asked for on the call.

### Track 7. The physics sheet (reading, no compute)

For lamella, vesicles and placenta: each fact, its normal range, where the number comes from, and whether our labelled
data obeys it. A physics rule is four things: a property to measure, its normal range for that kind of object, how far
outside is serious, and where in the image it broke. Rules belong to the object (lamella, vesicle, villous tree), not to
2D or 3D. Check every rule against the true masks first. "One connected piece" sounded right and the true WL011
mask has 525 pieces. Nobody has to approve it before the
run.

### Track 8. Gallery and one page per technique (CPU, last)

For each technique on the shortlist: what it does in one sentence, scores with one mask and with several, the mistakes it
catches, where it fails, three hits, three misses, three false alarms, and a suggestion to keep or drop it.

### Extra: one heavy yardstick (GPU, only if idle)

One neural quality judge trained on the track 1 masks. Not to ship. It shows how much we lose by staying simple.

## Order

Tracks 1, 2 and 7 start together: the GPU makes masks while the CPU scores techniques. 3 and 6 follow 2. 4 starts when
track 1 has its first masks. 5 and 8 come last. Have a first result for every track by about 05:00, then improve.

## What tonight cannot settle

- How good the score is on new 3D volumes like ours, with certainty. Damaged copies and outside data add many test masks,
  but only 7 volumes of our own have a true answer.
- Why a rule works. Results decide which rules stay. A quick look by someone who knows the images, in the morning, is there
  to catch a rule that works by accident, not to approve each one.
- What the organisers score on the hidden lamella set. We report all three jobs.

## Open

- **Will:** OK to run this, and to the interface? If so, please replace your draft with a link here.
- **Fred:** does your literature review cover track 7, the physics facts and their sources?
- **Organisers:** are the 3D candidates real model output or damaged copies?
