# E39: tie-breaks in the shipped vesicle order (all given masks)

Tied pairs: 44 in 41 of 47 volumes; truth gap inside a pair: median 0.021.

| truth | pairs | file name (now) picks the better | mean overlap | reference |
|---|---|---|---|---|
| leave-one-out vote (loop + sealed) | 40 | 62% | 57% | 50% |
| real label (5 labelled, once) | 4 | 50% | 25% | 75% |

| truth | order inside a volume: file name (now) | mean overlap | reference |
|---|---|---|---|
| leave-one-out vote | 0.890 | 0.887 | 0.884 |
| real label | 0.890 | 0.876 | 0.895 |