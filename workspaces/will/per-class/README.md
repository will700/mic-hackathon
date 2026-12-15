# Per-material check of the lamella masks (Fred's request)

Answers `workspaces/fred/request-for-will-per-class.md` at full resolution on the 132 dev images. Findings:
`docs/notes/2026-12-15-lamella-per-material.md`. Tables: `results.md` (generated).

- `per_class.py`: grades every mask alone, per material (edges at 3 border widths, self-learned image fit, physics,
  a check aimed at model_3's dim-lamella mistake), each with no levelling, a per-material plane, or a flat field.
  Also Dice between every pair of masks. Never reads the key. `uv run per_class.py -j 32`: 80 s on the workstation
  with 32 workers (about 300 MB each). Writes `data/_work/per_class/grades.json`.
- `score.py`: reads the key, writes `results.md`. Intervals re-draw whole milling sequences; "CV best" picks each
  family's setting on four folds and scores the fifth.
