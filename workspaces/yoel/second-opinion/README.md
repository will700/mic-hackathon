# A second opinion: scoring one lamella mask without other masks

_2026-12-16, 09:30 UK, Yoel with Claude. Source: Yoel's point that the judge must work with one mask. Code: `second_opinion.py`, every score in `scores.csv`. Status: **failed, dropped in this form.**
Method and pass mark were pushed before any result (commit 32365b3). One try._

A small network learned from the corrected masks of other milling sequences, then scored each mask by how likely it found it. It failed both tests, because it knows the images less well than the masks it was grading.

| 132 dev images, 42 sequences | Second opinion | Bar |
|---|---|---|
| **One mask:** is this given model mask in the worst quarter? (0.5 is luck) | 0.57 (0.40 to 0.73) | 0.84, loose pieces |
| **Four masks:** finds the corrected one (luck 25%) | 18% per image, 17.5% per sequence | 61%, 50%, `energy_l1` |
| Added to `energy_l1` | 35% per image | 61% |

- **Why:** on unseen sequences the network gets 86 to 94% of pixels right. The given model masks get 99.3 to 99.7%. The marker is weaker than the students.
- **A better-trained network would help only so far.** Will's overnight lamella models, longer on a real GPU, reach 98.1% on average (`l_s0`, `l_s1`), still several times more wrong than the masks. That could catch big mistakes, but not choose between
  masks that differ in 0.3% of pixels. This is an estimate from pixel accuracy, not a test.
- **What still works best on one given lamella mask:** loose pieces, 0.84 (0.73 to 0.90).
- **Limit:** a small network with 1,000 short steps on a laptop. It does not rule out large ready-made models, which Will's day run is testing.
