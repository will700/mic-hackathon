# Mock-up of the product, and its design system

_2026-12-15, Yoel with Claude. Status: second version, clickable, not a finished product. The design behind it and the settled
interface: `docs/notes/2026-12-15-product-system-design.md`. The design system, with a source for each rule:
`app/design-system.html`._

**Open it:** pull, then double-click `app/index.html`. No server, no data download.

**What is real:** the images, the masks, the places marked and the counts in the reasons. **What is not:** every score, every
cut-off, and how many cases land in each route. The run is a replay. Do not quote these numbers. The human-corrected lamella
masks are left out, as a real user would not have them.

## How it works for a person

1. **Open a folder** and watch the inbox fill. Each case is accepted, sent back, or kept for you.
2. **Read the result of a case:** which mask is best, every mask's score, the error map, and what the tool decided.
3. **If it needs you, answer "what is inside the outline?"** for each place where the masks disagree. The area is left uncoloured, and the tool does
   not say which mask claims what until you have answered.
4. **Decide.** Your answers re-rank the masks: "mask 3 fits what you saw, the tool had ranked mask 1 first".
5. **Export** the decisions, the scores and ranking, or your answers.

| Try | Address |
|---|---|
| The start, then "Take the tour" | `#/start` |
| The result of a lamella case, then its questions | `#/case/img_0146` |
| A 3D case: scroll through the slices | `#/case/vesicle_044` |
| One mask only | `#/case/img_0096` |
| A case the tool accepted. Disagree with it | `#/case/img_0094` |
| A file that cannot be read | `#/case/img_broken` |

Keys: the number of the material, `E` something else, `U` not sure, `C` check the places, then `A` accept, `I` retake the image, `M` redo the masks. Arrows
move through slices, `+` and `-` zoom.

## What changed from the first version, and why

Checked against Yoel's UX course book, Nielsen's heuristics and Microsoft's human-AI guidelines, then tried cold by an AI agent
playing a biologist and a hackathon judge. **First real user, Will, 15 Dec: did not know where to click.** Since then one blue thing per
screen is the next step, and **Take the tour** walks a new person through one real image. The agent found these, all fixed: answers were missing from
the export, disagreeing with an accepted case did nothing, answers did not help choose between masks, the number keys changed
meaning from place to place, and the undo message covered the slice slider.

## Not in it yet

Opening a real folder, pinch zoom on a phone, saving answers next to the data.

Borrowed ideas: [cryoSPARC, Manually Curate Exposures](https://guide.cryosparc.com/processing-data/all-job-types-in-cryosparc/exposure-curation/interactive-job-manually-curate-exposures)
(a rule for the bulk, then one at a time), [MRIQC](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11526949/) (ratings stay in local
files), [CVAT](https://docs.cvat.ai/v1.5.0/docs/manual/advanced/review) (Accept finishes a job, Reject sends it back a step). Read
from their documentation. Inspicado was down on 15 Dec.

`make_results.py` is the fake judge. `uv run workspaces/yoel/mockup/make_results.py` rebuilds `app/results/` from `data/_web/` in about
10 seconds. It uses lamella `dev` images only and stops if an answer leaks into the results.
