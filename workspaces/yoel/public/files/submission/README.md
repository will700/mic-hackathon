# Our ranking of the 3D masks

| File | Holds |
|---|---|
| [vesicle_ranking.csv](vesicle_ranking.csv) | 47 volumes with 8 masks each |
| [placenta_ranking.csv](placenta_ranking.csv) | 20 volumes with 10 masks each |

- **One column, `file`:** the file names as they were given, without a folder.
- **The masks of a volume stand together, the best one in the top row.** The order of the volumes means nothing.
- **All volumes are in it,** also the 7 whose right answer was published. The order comes from judge v7, which does not read these answers.

**Made by** the tool in this repository: `[COMMAND] run FOLDER --ranking`. It gives these two files again, byte for byte. How good the order is: [evidence](../evidence/README.md).
