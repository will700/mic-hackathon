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

| # | Suggestion | Numbers, with interval and number of sequences or volumes | Sure, leaning or open |
|---|---|---|---|
| D1 | **First pass (00:15):** no fixed groups | Spot, one mask: `by_job` 0.95 (0.91 to 0.97) vs `pillars` 0.90 (not level), `flat` 0.91. Several masks: `by_job` 0.95 to 0.96, `pillars` 0.93 to 0.94 (level). `by_need` = `pillars` in practice. 3 datasets, 42 sequences + 39 volumes | leaning |
| D2 | **First pass:** one recipe per job | Picking: a single check is level with all designs (lost 0.013). Spotting: a 2 to 3 check recipe wins. The best picker (small loose pieces) is not the best spotter with others (agreement) | leaning |
| D3 | **First pass:** only the number of masks matters | R7: image router never beats Fixed (vesicles interval rules out a useful gain; lamella level with the shuffled control). R1: no routing signal on any dataset | leaning, close to sure |
| D4 | **First pass:** whole mask for the score, regions for the map | `by_region` as a score fails on vesicles (spot 0.28, pick lost 0.67) and is not better elsewhere; as a map it is the best 'where' (all maps: 59% / 57% / 25% of wrong pixels in 10% of area) | leaning |
| D5 | **First pass:** 2 to 3 checks per job | Forward selection on training folds, scored on left-out folds: the gain stops at 2 to 3 checks, more is flat or worse (lamella one mask 0.88 > 0.92 > 0.92 > 0.93 > ... 0.88 at 8). Lamella one-mask recipe identical on 5 of 5 folds: loose pieces, edges on real edges, Pt layer cover. 3D orders vary between folds | leaning |
| D6 | **First pass:** yes on lamella and placenta, fragile on vesicles | One-mask spot: lamella 0.92, placenta 0.99, vesicles 0.94 but its best check falls to 0.78 without our one broken model. `image_average` control 0.77 | leaning |
| D7 | **First pass:** do not name a mistake yet | Named reason = real main mistake in 0.00 to 0.53 of bad masks; always naming the commonest kind gets 0.59 to 0.68 | leaning |
| D8 | **First pass:** one shared recipe for one mask; per-object recipes when there are other masks | Recipe chosen on the other two datasets, applied to the third (centre and scale from its own values, label-free). One mask: loose pieces + edges on real edges, lamella 0.92 (own 0.92), placenta 0.94 (own 0.99), vesicles 0.90 (own 0.94). Several masks: own recipe better by 0.03 to 0.09. SynapseNet (unseen, real labels) pending | leaning |
| D9 | **First pass:** warning only | R6: wrong accepts at 10/20/30% reviewed unchanged on all three datasets | leaning |

Then, below this table: the recommended design in five sentences, what would change our minds, and a **draft** entry for `docs/decisions.md`. Do not add it to the ledger.
That is for the team at 09:00.

## If the pillars go

- **The judge's format** (`shared/interface/judgement.py`) fixes three names under `pillars`. It would become a list of reasons, each with a name, a score
  and a sentence. It is settled for tonight, so nobody changes it before the decision.
- **The app** stays as it is if it shows whatever reasons it is given, instead of three fixed boxes.
