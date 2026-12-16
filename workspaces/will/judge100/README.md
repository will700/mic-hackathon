# judge100: a learned pick of the corrected lamella mask

_2026-12-16, Will with Claude. Status: running; results below when the runs end._

Question: the shipped judge finds the corrected lamella mask among the 4 in 66% of dev images (56% per milling sequence) with hand-made rules
(one piece, then image fit). Can a small network trained on the corrected masks of OTHER milling sequences do better?

- `learned_pick.py MODE`: trains and scores in the 5 grouped dev folds. MODE `mask` (the mask alone: tests whether a person's mask can be told by its
  drawing style), `img` (mask and image), `set` (mask, image and what the other three masks say). Never reads the holdout.
- `compare.py`: the same images against the shipped order (day run E24 cache), per image and per sequence, with a paired interval.
