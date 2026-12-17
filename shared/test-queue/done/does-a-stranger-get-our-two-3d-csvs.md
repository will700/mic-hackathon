# Does a stranger get our two 3D CSVs and the lamella picks from a fresh clone of the public repository?

- **Added:** 2026-12-17, Will
- **Why it matters:** The organisers hold the labels and must run our code: for lamella on 169 images we do not have. If a clean clone on another computer gives other CSVs or fails, what they score is not what we tested. If it passes, the README can name three commands.
- **How:** On a computer that is not Will's workstation, with no data/_work cache: clone, download the three Zenodo sets as README.md says, run workspaces/will/submission-3d/make_csv.py and compare both CSVs byte for byte with the committed ones; run workspaces/will/organisers-run/lamella_rank.py on the lamella folder with key.csv moved away (expect 169 rows, no problem rows). Checked on the workstation on 17 Dec: the score cache was rebuilt after the last change to judge v7 and the committed CSVs equal it.
- **Time:** 45 min
- **Needs:** the repository made public; a second computer (Yoel's laptop or CSF3)
- **Owner:** Yoel, since 2026-12-17
- **Source:** workspaces/will/organisers-run/README.md
- **Result:** 2026-12-17. Yes. 17 Dec, Yoel's laptop, installed with uvx from a fresh clone of the public tree, no cache: grounded run FOLDER --ranking gives both 3D CSVs byte for byte (376 and 200 rows; vesicles 6 min, placenta 21 min, 3.8 GB at most). Lamella: run on the 132 dev images only, without the key: 132 rows, 0 problems, corrected mask first in 95, as on the card of judge v7. Not run on the 37 held-back ones this way, and not with a fresh download of the data.
