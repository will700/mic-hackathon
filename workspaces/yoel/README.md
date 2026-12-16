# Yoel's workspace

Only Yoel and Yoel's Claude write here. Everyone can read it. Rules: `AGENTS.md`, "Workspaces".

## What's here

`draw-value/`: what an expert's answers alone can fix in a lamella mask, and what would need drawing.

`mockup/`: **worth a look.** Clickable mock-up of the product with placeholder scores, and its design system. Open
`mockup/app/index.html`, no setup.

`technique-example/`: one technique per pillar, run on one lamella image, with a picture. Explained in
`docs/notes/2026-12-15-deliverable-hld-proposal.md`, "What a technique is".

`judge-router/`: can the image tell us which technique to trust? Run `router.py`, then `one_checked_frame.py`. Findings:
`docs/notes/2026-12-15-judge-router.md`.

`pillar-combos/`: which pillar spots a bad lamella mask, alone and combined. Physics does it with one mask.
`given-masks/`: the overnight judge on the 3D masks we were given (16 Dec). Good with all masks together, fails with one.
`review-order/`: what an expert should check first: how sure the judge is says whether a place is a real mistake, its size does not (lamella, 16 Dec). **Worth a look:** `EVAL.md` tests orders with a perfect and three simulated experts: sure places first, then stop. `EVAL-2.md`: cleverer orders did not beat it; asking "which outline fits, A or B" got more right answers.
`lab-learns/`: can a person's first checks save later ones (16 Dec)? Yes for a lab with one model: a limit of its own, and one answer for a whole series of near-identical images. Not on the app's list of today.
`model-page/`: is the app's page "Where your models go wrong" true? Its main claims hold on lamella. **Worth a look:** which mask the judge puts first when there are only the three model masks (16 Dec).
`second-opinion/`: scoring one lamella mask with a small trained network (16 Dec). Failed, dropped.

The experiment bench moved to `shared/bench/` on 15 Dec so anyone can change it. The data explorer moved to `shared/explorer/` on 15 Dec (see `shared/README.md`).
- `overnight-checks/`: quick checks of the assumptions in Will's overnight plan (lamella dev). Results are in
  `docs/notes/2026-12-15-lamella-signal-sweep.md`. `proxy.py`, `shared_errors.py` and `vote_as_truth.py` are the 3D ones:
  `docs/notes/2026-12-15-3d-agreement-as-stand-in.md`.
