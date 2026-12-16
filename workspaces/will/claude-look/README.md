# Claude looks: can a vision model rank placenta masks by eye? (16 Dec)

_Will with Claude. Status: done, one pass. Findings: `docs/notes/2026-12-16-claude-looks-placenta.md`._

- `render.py`: the pictures Claude used to pick the best WL014 candidate, for any placenta volume, with the candidates shuffled into slots A to J
  and no names. Writes `data/_work/claude-look/calls/cNN/` (pictures, not in git) and `keys/cNN.json`.
- `prompt.md`: what each blind agent was told. `answers.json`: the ten rankings they returned.
- `score.py baselines`, then `score.py` -> `report.md`: the rankings against the real labels (WL011, WL019) and against judge version 5 and
  simple agreement rules; WL006 and WL007 (no label) against the judge.
- `reference_on_odd.py` -> `reference_on_odd.json`: what a reference model that never saw WL006 and WL007 marks there (it sides with the two big masks).
