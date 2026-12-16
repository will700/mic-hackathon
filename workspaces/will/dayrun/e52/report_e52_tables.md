# E52 tables: spotting the worst quarter of single given lamella model masks

396 masks, 42 sequences; bad = accuracy below 0.9957.

| rule | AUROC (95% interval, sequences redrawn) |
|---|---|
| v6 | 0.896 (0.827 to 0.941) |
| physics | 0.887 (0.820 to 0.933) |
| edge | 0.761 (0.643 to 0.860) |
| shape_frag | 0.837 (0.735 to 0.909) |

v6 minus shape_frag: +0.059 (+0.017 to +0.114)