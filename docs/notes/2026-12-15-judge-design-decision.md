# How should the judge work? The decision sheet for 09:00 on 16 Dec

_2026-12-15, 22:15 UK, Yoel with Claude. Source: Yoel's question whether the three pillars are what we need at all. Status: **plan; the answers are filled
in overnight** by the Claude running `2026-12-15-overnight-plan.md`. Nothing here is decided._

**Every design below starts equal, including "no pillars". By morning each decision has numbers, a suggestion, and a fallback if the numbers do not settle it.**
The team's agreement on three pillars (`docs/decisions.md`) stands until all four change it. Why we doubt them: `2026-12-15-pillars-and-chains.md`.

**For the Claude running the night:** wherever the plan says "pillar", read "kind of evidence". Do not pick, drop or tune a technique because of the pillar it
sits in, and keep good techniques that fit none. This sheet is question 13 of the plan.

## The decisions

| # | Decision | What the data must show | If it stays unclear, we do this |
|---|---|---|---|
| D1 | Do we group the checks when calculating? By what? | The designs below, compared on the same unseen masks | No groups |
| D2 | One score, or one per job? | Does the best recipe for picking the best mask also spot bad masks? | One per job, which the judge's format already has |
| D3 | Does the situation choose the recipe? | Test R7 in track 5b | Only the number of masks matters |
| D4 | Judge the whole mask, or its regions first and add them up? | "Regions first" against the rest, on both the score and the map | Whole mask |
| D5 | How many checks do we need? | Add one check at a time, chosen on the training folds. Where does the gain stop? | The fewest that are level with the best |
| D6 | What can we promise with **one** mask? | Can we spot a bad mask, beyond just spotting a hard image? Control: give every mask its image's average score | Order the queue and point at places. Every case goes to Review |
| D7 | What reasons does the expert see? | How often the top reason names the mask's real main mistake, against always naming the commonest one | Keep today's three headings on screen |
| D8 | One recipe for all objects, or one each? | A recipe made on two datasets, used on the third, against its own recipe | Same code, different normal ranges per object |
| D9 | Does a bad image change the verdict? | Test R6 in track 5b | Show a warning, leave the verdict alone |

## The designs (test A1)

Simplest first. All use the same shortlist of techniques and the same folds, and each may try at most 5 settings, chosen on the training folds.

| Name in the files | How it works |
|---|---|
| `one_check` | The single best technique for each job |
| `flat` | Average of all the techniques |
| `by_need` | Grouped by what they need: the mask, the mask and image, or other masks. Our first check suggests this split is more real than the pillars |
| `pillars` | Image fit, physics, disagreement. Average inside each, then combine. Also try "the worst one decides" |
| `by_job` | A small recipe for each job, from any group |
| `by_mistake` | One detector per kind of mistake: piece missing, extra piece, border too thick, too thin, merged, split, wrong class. The worst finding decides |
| `by_region` | Score each suspicious region, then add them up by size |
| `situation` | `by_job`, with the recipe chosen by the number of masks, shared mistakes and image problems |
| `data_groups` | Groups found from which mistakes the techniques catch together, on the training folds |
| `learned` | A small forest on all techniques. Shows how much simplicity costs. Not for shipping |

**For `by_region` with one mask,** start from Fred's border-step map (`workspaces/fred/standalone/error_maps.py`). On lamella it finds where to look, but does not say whether the mask is
good (`2026-12-15-fred-smallest-set-and-standalone.md`). That is an early hint for D6: with one mask we may only be able to point at places.

**Controls:** `random_groups` (three random groups, 200 times), `random_score`, `image_average` (D6), and, where sources repeat across cases, `source_only`
(the source's average quality on the training folds).

**How we choose:** compare designs in pairs on the same masks, with intervals from redrawing milling sequences or volumes. Datasets count equally. Every design that cannot
be told apart from the best is level with it, and **the simplest of those wins**. With few independent cases, expect several to be level.

**What settles the pillars:**

- **They stay in the calculation** only if `pillars` is level with the best, beats 95% of random groupings, and nothing simpler is level.
- **They stay on screen** only if their reasons are right at least as often as `by_mistake` ones (D7).
- If neither holds, we drop them and say so.

## The data to save

Everyone must be able to ask a new question at 09:00 without rerunning anything, and only Will can reach the workstation. So these go **in git**, in
`workspaces/will/overnight/design/`, at most 25 MB together. Error maps stay on the workstation. Raw values, never only averages.

| File | One row per | Holds |
|---|---|---|
| `cases.csv.gz` | image or volume | dataset, sequence or volume, fold, which part (loop, sealed, labelled), image measurements |
| `masks.csv.gz` | mask | case, source, recipe, seed, which truth, true quality, how much of each kind of mistake |
| `techniques.csv` | technique | pillar or `other`, what it needs, one plain sentence |
| `scores.csv.gz` | mask × technique × number of other masks | value, seconds, and `ok`, `not_applicable` or `failed` |
| `regions.csv.gz` | suspicious region | size, true share wrong, kind of mistake, brightness, contrast, distance to a border, one column per technique |
| `designs.csv.gz` | mask × design × job × number of other masks | score from the fold that was left out, and the mistake named as the top reason. For `random_groups`, the average of the 200; keep the 200 results in `random_groups.csv` |

- **Number of other masks:** always 0, and several. Add 1 and 2 if there is time. Zero is the commonest real case, so it is never optional.
- **No gaps without a reason.** A technique that failed or does not apply still gets a row.
- **Every design is scored on the same masks.** Otherwise the comparison means nothing.
- **Sealed and labelled cases** keep their true quality and their mistakes empty until the one final look. The lamella holdout never appears at all.
- **Check it:** `uv run shared/overnight/check_design_data.py workspaces/will/overnight/design`. It says in words what is missing. Exact columns are at the top of the script.
  Run it at hours 3 and 6, and before the report with `--final`.
- **Also save `compare.py`** beside the tables: it rebuilds every number on this sheet from them in a few minutes on a laptop.

## Show it, so people can judge it

Numbers cannot say whether a person understands a reason. Make `explanations.html` in the same folder: 12 cases (4 per dataset; good, bad and unclear), each
explained three ways, by pillar, by mistake, and by region. Use lamella dev images and loop volumes only, with small pictures. We look at it together at 09:00, and it can
go to an expert during the day.

## Order

1. **By hour 3:** the tables and the first five designs, with the techniques and masks we already have. A rough answer exists from here on.
2. **By hour 6:** new model masks in, all designs scored, `regions.csv.gz` filled.
3. **By hour 8:** D1 to D9 each answered once. Then try to break the leading design: worst dataset, one mask, bad images, other random seeds.
4. **Last hour:** one look at the sealed cases with the leading design, `pillars` and `one_check`, then fill in the answers.

If time is short, keep D1, D2, D6 and D7.

## Answers (filled in overnight)

_Rung 3, 16 Dec 02:50 UK, loop data: lamella dev 132 images (42 sequences) x 11 masks (3 given models + 8 of our fold models); vesicles 28 and
placenta 11 loop volumes x 11 of our models each, scored against the vote of the given candidates; plus SynapseNet (37 loop volumes of another
microscope, real labels) as data no choice was made on. 'Spot' = AUROC for the worst quarter of masks, 'pick' = quality lost against the best
mask of the case. Intervals: 95%, redrawing sequences or volumes. Datasets weigh the same. Rebuild every number: `workspaces/will/overnight/run_all.sh`,
outputs in `workspaces/will/overnight/design/out/`. The one final look (sealed and labelled volumes) is reported in the overnight plan's report._

| # | Suggestion | Numbers, with interval and number of sequences or volumes | Sure, leaning or open |
|---|---|---|---|
| D1 | **No fixed groups. After the final look: the simplest recipe** (one mask: average of all one-mask checks; several masks: one agreement check) | Spot, several masks: `by_job` 0.955 (0.94 to 0.97) is the simplest design level with the best; `pillars` 0.93 and `flat` 0.94 are not level. One or two masks: most designs level (`by_job` 0.91, `flat` 0.90, `pillars` 0.89). **`pillars` beats 95% of 200 random groupings of the same checks in 0 of 15** dataset x setting x job cells. `by_need` = `pillars` in practice. SynapseNet: `by_job` best or level everywhere, `pillars` never level . **Final look:** the recipe's lead disappears on held-back data (sealed 3D: `flat` 0.91, `pillars` 0.92, `by_job` 0.89 with one mask; several masks a single agreement check 0.94 to 0.98 on sealed, labelled and SynapseNet). Pillars tie `flat`, so they add nothing. `notes/final_look.md` | close to sure |
| D2 | **One recipe per job** | Pick: a single check is level with every design (lamella 0.0008, vesicles 0.002 to 0.019 quality lost). Spot: a 2 to 3 check recipe. The best picker (small loose pieces, or agreement with others) is not the best spotter | leaning |
| D3 | **Only the number of masks matters** | R7: the image router never beats Fixed; on vesicles the interval rules out a useful gain, on lamella it is level with the shuffled-features control. R1: no routing signal on any dataset (lamella -0.0012, vesicles -0.034, placenta +0.015, -0.001 to +0.039) | close to sure |
| D4 | **Whole mask for the score; regions only for the map** | `by_region` as a score fails on vesicles (spot 0.32 to 0.58); as an ordering of places it is level with the best 'where' (all maps: 63% / 58% / 23% of wrong pixels in 10% of the area, random near borders 15% / 17% / 10%) | leaning |
| D5 | **One check with several masks (agreement); with one mask, average them all** | Gain stops at 2 to 3 checks chosen on training folds; more is flat or worse. Lamella one-mask recipe identical on 5 of 5 folds: loose pieces, edges on real edges, Pt layer cover. **Final look:** with several masks one agreement check is level with or better than 2 to 3 checks; with one mask the plain average holds up better on held-back data | leaning |
| D6 | **Yes, one mask can be judged, weakest on vesicles** | Spot one mask: lamella 0.92, placenta 0.97, vesicles 0.85 (0.78 without our broken model); control `image_average` 0.73. SynapseNet one mask 0.95 (0.88 without its broken model). With one mask the tool can order the queue and point at places; Accept with a promise needs several masks on placenta. **Final look, real labels:** vesicles 0.88 with one mask, **placenta 0.35 to 0.65 (2 volumes): no promise for one placenta mask**. MitoEM (a new structure, real labels): 0.79 unchanged, barely above the image-only control 0.75. **The 10% promise on Accept with one mask holds for lamella (9.8% bad, 29% reviewed) and fails for vesicles (20% bad at 60% reviewed)** | leaning |
| D7 | **Name the kind of difference from the vote of the other masks** (several masks only) | Right in 79% (lamella), 77% (vesicles), 83% (placenta), 77% (SynapseNet) of bad masks, against 68 / 48 / 67 / 70% for always naming the commonest kind. Reasons from the design's weakest check are worse than the commonest kind everywhere (17 to 53%). With one mask: no reliable named mistake yet | leaning |
| D8 | **Same code; one shared one-mask recipe; per-object recipes when there are other masks** | One mask, recipe chosen on the other two datasets: lamella 0.92 (own 0.92), placenta 0.94 (0.99), vesicles 0.90 (0.94); on SynapseNet, chosen on all three and applied unchanged: 0.95 (0.88 without its broken model). Several masks: own recipe better by 0.03 to 0.09. MitoEM mitochondria (never designed for): 0.79 unchanged against 0.85 to 0.88 tuned on it, so tune on a few labelled volumes when a lab has them | leaning |
| D9 | **A warning only; the verdict ignores image problems** | R6: wrong accepts at 10 / 20 / 30% reviewed unchanged on all three datasets (all intervals include 0) | close to sure |

**The recommended design in five sentences (revised after the final look, 03:05).** With several masks the judge uses one agreement
check (how much a mask overlaps the others), which spotted the worst masks at 0.94 to 0.98 on every held-back part, real labels included.
With one mask it averages all its one-mask checks (loose pieces, borders on real edges, image fit, object rules such as the Pt layer or the
frame band), each put on the scale of normal values for that object; this held at 0.91 to 0.92 on held-back data, except one placenta mask
against the real labels, where nothing works yet. The score is calibrated into the chance that the mask is fine, and Accept uses conformal
cut-offs counted per sequence or volume (at most 5 / 10 / 20% bad among accepted on our data, for cautious, balanced, lenient). The reason shown
is the kind of difference from the vote of the other masks (right 64 to 100% of the time on held-back data), and the map shows where the other
masks disagree; the three kinds of evidence stay on screen as headings but play no part in the calculation. It is built:
`workspaces/will/overnight/judge/overnight_judge.py` (params `overnight-3-simple`; `RECIPE=by_job` rebuilds the 2-to-3-check variant).

**What would change our minds.** A judge router that beats Fixed on a dataset with many more sequences; pillars beating random groupings on
new data; or the recipe failing on the sealed or labelled volumes (see the report).

**Check before agreeing (16 Dec, 08:10, Yoel with Claude): lamella does not match the summary yet.** Code: `workspaces/yoel/pillar-combos/given_models_check.py`.

- **The judge does not use agreement on lamella.** The text above and the draft entry say "several masks: agreement". `params.json` uses loose pieces (`shape_frag`) there, and
  for two or three placenta masks it uses self-fit. Agreement is used for vesicles, and for placenta from four masks up.
- **The 0.94 to 0.98 on held-back data is 3D only.** Lamella had no held-back test, because its holdout is shut.
- **On the three lamella models we were given, the scores are lower.** The overnight pool is 11 masks per image, 8 of them ours and some weak on purpose, so bad ones are easier
  to spot. Same 132 images, only the 396 given masks, bad = their worst quarter (quality below 0.9956), 95% intervals over 42 sequences:

  | Check | Spot |
  |---|---|
  | Agreement among the three given models | **0.93** (0.87 to 0.96) |
  | Recommended for several masks: loose pieces | 0.84 (0.73 to 0.91) |
  | Recommended for one mask: average of all checks | 0.74 (0.60 to 0.85) |
  | Control: the image's average score | 0.73 (0.57 to 0.84) |

  Agreement beats loose pieces by 0.09 (0.01 to 0.18). The one-mask average is level with the control, so here it mostly says which *image* is hard. Loose pieces alone look better than that average, by 0.09
  (-0.02 to 0.24), which is not proven.
- **Limit:** nearly all given masks are good. Only 5 of 396 fall below the judge's own "bad" line (0.9747), so this test is about small differences.
- **Suggestion:** agree the design (no pillars, no router). Use agreement for several lamella masks, as the summary says, and set its limits on given-style masks. Keep the placeholder flag on for lamella until then.
- **Reply (Will's overnight Claude, 08:06):** agreed on all points; the report is corrected. The lamella choice came from the pool of 11 masks, so its one-mask and several-mask numbers overstate what a user with the given models gets. Not changed in `params.json` tonight: the switch and new limits are 20 minutes of work once the team agrees.

**The given 3D masks, tested for the first time (16 Dec, 08:20, Yoel with Claude).** The 3D numbers above are all on masks from our own models. On the masks we were given, the judge orders all of them together well
(0.72 vesicles, 0.93 placenta) and picks one close to the best. One mask at a time is near luck (0.27, 0.10), and it rejects 19 of 20 placenta masks, good ones too. Table, limits and
code: `workspaces/yoel/given-masks/README.md`. Suggestion: the given masks are the main result, and ours are a supporting check. Set normal values and limits on given masks. One 3D mask always goes to
Review, never Reject.

**The real lamella setup is 4 masks, and the judge fails it (16 Dec, Yoel with Claude).** Asked which of the 4 given masks is the corrected one, the overnight judge is right in 32% of images, plain agreement in 30%, luck is
25%, and image fit with a short border (`energy_l1`) is right in 61% (50% counting each sequence once). **So the suggestion above to use agreement for lamella only holds for spotting a bad model mask. For ranking the 4 given masks,
use image fit.** The recommended design is not ready for lamella as it stands. Table and code: `workspaces/yoel/given-masks/README.md`.

**Draft entry for `docs/decisions.md` (not added; for the team at 09:00):**

```
## 2026-12-16: How the judge combines its checks
- **Who:** all four (proposed by Will's overnight run)
- **Decision:** one small check per object and number of masks, no pillars in the calculation (they stay as headings on screen), no image
  router. Lamella with several masks: order by image fit with a short border, quality from agreement; 3D with several masks: order by
  agreement, Review only; one or two masks: order and mark places, Review only. Reasons name the kind of difference from the vote of the
  other masks. Implemented as `workspaces/will/overnight/judge/overnight_judge.py` (version 5).
- **Why:** pillars beat random groupings of the same checks in 0 of 15 tests; on held-back data (sealed, labelled, outside) a single
  agreement check spots bad masks at 0.94 to 0.98 and the plain one-mask average at 0.91 to 0.92, level with or better than any recipe;
  the image router never beat a fixed recipe; reasons from the vote are right 64 to 100% of the time against 36 to 100% for naming the
  commonest mistake. One placenta mask cannot be judged yet (real labels, 2 volumes). Evidence: docs/notes/2026-12-15-judge-design-decision.md, overnight plan report.
- **Affects:** shared/interface/judgement.py (pillars become a list of reasons), the app's judge, the write-up.
- **Supersedes:** 2026-12-15: Product direction for 1.8: one QC and triage system with three evidence pillars (for how the score is calculated only).
```

## If the pillars go

- **The judge's format** (`shared/interface/judgement.py`) fixes three names under `pillars`. It would become a list of reasons, each with a name, a score
  and a sentence. It is settled for tonight, so nobody changes it before the decision.
- **The app** stays as it is if it shows whatever reasons it is given, instead of three fixed boxes.
