# mic-hackathon
MIC hackathon project

MIC hackathon, challenge 1.8: **segmentation quality assessment without ground truth**.
Team: Will, Fred, Yoel, Giorgia. Claude rules: `CLAUDE.md`. Decisions: `docs/decisions.md`.

## Layout

| Folder | What it holds |
|---|---|
| `workspaces/<name>/` | Each person's own working space. Only its owner writes there; everyone can read it |
| `shared/` | The team's combined work, and what we submit |
| `docs/` | Shared context: `decisions.md`, `notes/` (findings, research, how-tos), `reference/` (source material) |
| `data/` | Datasets, git-ignored |

## Data (git-ignored, download yourself, ~14 GB)

| Folder | Dataset | Zenodo | Size |
|---|---|---|---|
| `data/cryoet/` | Synaptic vesicle segmentations in cryoET: 47 tomograms, up to 8 predictions each, 5 with ground truth | [24830753](https://zenodo.org/records/24830753) | 3.4 GB |
| `data/placenta/` | Synchrotron CT of human placenta: 20 tomograms, up to 10 predictions each, 2 with ground truth | [24831145](https://zenodo.org/records/24831145) | 9.4 GB |
| `data/fibsem/` | Cryo-FIB-SEM lamella milling: 169 2D images, up to 4 predictions each; `key.csv` has the answers | [24786597](https://zenodo.org/records/24786597) | 1.1 GB |

```bash
cd data
curl -L -o cryoet/CryoET_Synaptic_Vesicle.zip "https://zenodo.org/records/24830753/files/CryoET_Synaptic_Vesicle.zip?download=1"
curl -L -o placenta/dataset.zip "https://zenodo.org/records/24831145/files/dataset.zip?download=1"
for f in data.zip data.csv key.csv labels.csv data_preview.png; do curl -L -o fibsem/$f "https://zenodo.org/records/24786597/files/$f?download=1"; done
```
