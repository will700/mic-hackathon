# Mock-up of the product, and its design system

_2026-12-15, Yoel with Claude. Status: clickable mock-up, not agreed by the team. The design behind it is
`docs/notes/2026-12-15-product-system-design.md`._

**Open it:** pull, then double-click `app/index.html`. It needs no server and no data download. The design system is
`app/design-system.html`. Screenshots are in `shots/`.

**What is real:** the images, the masks, the places marked (where one mask differs from most of the others) and the counts
in the reasons. **What is not:** every score, every cut-off, and how many cases land in each route. The cases were picked to
fill all three. Do not quote these numbers.

## Screens

| Screen | Address | What to look at |
|---|---|---|
| Queue | `#/` | Three routes with counts. The strictness switch moves cases between them |
| Case, 2D | `#/case/img_0034` | Places to check, grouped by question. One answer can settle the whole group (Fred's idea) |
| Case, 3D | `#/case/vesicle_044` | The bars above the slider show which slices have most to check |
| Case, one mask | `#/case/img_0096` | No ranking. The third check says why it was not used |
| Unreadable file | `#/case/img_broken` | Goes to a person. It cannot be accepted |
| Start | `#/start` | The front page of a public demo |

Keys on a case: `R` real problem, `F` looks fine, left and right arrows for slices.

## Choices worth arguing about

- **Accepted and Sent back have no green or red.** Those colours already mean lamella and crack on the image. Pink is the
  one signal, and it means "check here".
- **Accept is a plain button until every place is checked.** A wrong Accept is the costly mistake.
- **A stricter tool asks a person more often.** It does not reject more.
- **A person's decision survives a change of strictness.** cryoSPARC users have
  [complained](https://discuss.cryosparc.com/t/how-to-accept-specific-micrographs-in-manually-curate-exposures-job/13560)
  about the opposite.

## Borrowed from

- [cryoSPARC, Manually Curate Exposures](https://guide.cryosparc.com/processing-data/all-job-types-in-cryosparc/exposure-curation/interactive-job-manually-curate-exposures):
  cut-offs for the bulk, then Accept or Reject one at a time. Many cryo-EM users know this screen.
- [MRIQC](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11526949/): reports that open in a browser, ratings saved as local files.
- [CVAT review](https://docs.cvat.ai/v1.5.0/docs/manual/advanced/review): Accept finishes a job, Reject sends it back a step.
- Read from their documentation, not by using them. Inspicado was down on 15 Dec, so no app screens were studied.

## Not in it yet

Free zoom and pan (`panZoom` in `shared/explorer/web/lib.js` does this), 3D surfaces, comparing two masks side by side,
and saving answers to a file next to the data. Answers stay in the browser, and Export downloads a CSV.

## Change it

`make_results.py` is the fake judge. `uv run workspaces/yoel/mockup/make_results.py` rebuilds `app/results/` from
`data/_web/` in about 10 seconds. It uses lamella `dev` images only and stops if an answer leaks into the results.
