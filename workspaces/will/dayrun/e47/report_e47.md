# E47: an exact copy of one mask and judge v6's vesicle order

_16 Dec 2026, 19:49 UK, Will's day run (headless Claude). Test queue item `exact-copies-vesicle-v6`. Status: done. Code `copies.py`; cache `data/_work/dayrun/e47/`._

**Answer: yes, a copy lifts a mask under STAPLE, bad or not, so judge v6 should judge byte-identical masks once (copies share one score) before it orders 5 or more masks.** 47 vesicle volumes, each of the 8 given masks copied in turn:

- **One extra copy of a bad given mask puts it first in 18% of cases; two copies, 49%** (from 0%). Its mean rank goes from 6.9 to 4.9 and 3.4 out of 8.
- **Median overlap (v6 for 3 to 4 masks) is nearly immune:** a bad mask never reaches first, with 1 or 2 copies.
- **On our own models' masks** (11 per volume, real model mistakes) one copy lifts a good mask to first in 51% of cases (from 12%) and a bad one in 3%: the copy wins because it is a copy, whatever its quality.
- **The fix is exact by construction:** with each byte-identical mask judged once, the order is the one without the copy. E40 found the same fix helps placenta (WL011 0.89 to 0.95), where the given set itself contains copies. The given vesicle sets contain none, so the submission CSV is unaffected.
- **Not covered:** near-copies (two runs of one model): they are not caught by an exact check and may pull STAPLE the same way; models built alike share mistakes (Fred). The fix covers the case a user can make by accident (sending one file twice).

## E47: what an exact copy of one mask does to judge v6's vesicle order

Bad = leave-one-out Dice below 0.796 (given) or in the volume's worst quarter by truth (own masks). Ranks among the original masks; 1 = first.

| masks | copies | rule | copied mask | cases | mean rank before -> after | first before -> after |
|---|---|---|---|---|---|---|
| given | 1 | median | not bad | 282 | 3.54 -> 3.24 | 17% -> 17% |
| given | 1 | median | bad | 94 | 6.90 -> 6.06 | 0% -> 0% |
| given | 1 | staple | not bad | 282 | 3.69 -> 3.02 | 17% -> 37% |
| given | 1 | staple | bad | 94 | 6.94 -> 4.85 | 0% -> 18% |
| given | 2 | median | not bad | 282 | 3.54 -> 2.68 | 17% -> 24% |
| given | 2 | median | bad | 94 | 6.90 -> 5.07 | 0% -> 0% |
| given | 2 | staple | not bad | 282 | 3.69 -> 2.70 | 17% -> 44% |
| given | 2 | staple | bad | 94 | 6.94 -> 3.39 | 0% -> 49% |
| own | 1 | median | not bad | 376 | 4.64 -> 4.12 | 12% -> 13% |
| own | 1 | median | bad | 141 | 9.63 -> 9.50 | 0% -> 0% |
| own | 1 | staple | not bad | 376 | 4.68 -> 3.14 | 12% -> 51% |
| own | 1 | staple | bad | 141 | 9.52 -> 9.08 | 0% -> 3% |