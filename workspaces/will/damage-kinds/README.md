# Damage kinds: what is wrong with a placenta mask, in words (16 Dec)

_Will with Claude. Status: tested, a proposal; not in the team's judge. Findings and numbers: `docs/notes/2026-12-16-placenta-damage-kinds.md`._

- `damage_kinds.py`: `damage_kinds(mask, others)` -> `dict(value, reason, kinds, main, map)` (overnight technique format). Splits the
  difference between a mask and the vote of the other masks into six kinds and writes a sentence. No true label needed.
- `check.py`: `uv run check.py` -> `report.md` (WL014 table; WL011 and WL019 against the real labels) and `wl014_kinds.png`. About 5 minutes.
- `judge_with_kinds.py:judge_with_kinds`: judge version 5 unchanged, plus the sentence in the placenta reason with three or more masks.
  `uv run --with onnxruntime shared/app/run.py check-judge workspaces/will/damage-kinds/judge_with_kinds.py:judge_with_kinds --object placenta`
