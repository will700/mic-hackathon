# mic-hackathon
MIC hackathon project

MIC hackathon, challenge 1.8: **segmentation quality assessment without ground truth**.
Team: Will, Fred, Yoel, Giorgia. Agent rules: `AGENTS.md` (also loaded by `CLAUDE.md` and `GEMINI.md`). Decisions: `docs/decisions.md`.

## Layout

| Folder | What it holds |
|---|---|
| `workspaces/<name>/` | Each person's own working space. Only its owner writes there; everyone can read it |
| `shared/` | The team's combined work, and what we submit |
| `docs/` | Shared context: `decisions.md`, `notes/` (findings, research, how-tos), `reference/` (source material) |
| `data/` | Datasets, git-ignored |

## Data (git-ignored, download yourself)

Download once, into the main checkout. Every git worktree gets a `data` symlink to it automatically
(`.githooks/post-checkout`, needs `git config core.hooksPath .githooks` once per clone). It is the same folder, not a
copy: anything written or deleted under `data/` in one worktree changes it for all of them.

What each dataset contains, its size and checksums: `docs/notes/2026-12-15-challenge-1.8-brief-and-data.md`.

| Folder | Dataset | Zenodo |
|---|---|---|
| `data/cryoet/` | Synaptic vesicles in cryoET | [24830753](https://zenodo.org/records/24830753) |
| `data/placenta/` | Synchrotron CT of human placenta | [24831145](https://zenodo.org/records/24831145) |
| `data/fibsem/` | Cryo-FIB-SEM lamella milling | [24786597](https://zenodo.org/records/24786597) |

```bash
cd data
curl -L -o cryoet/CryoET_Synaptic_Vesicle.zip "https://zenodo.org/records/24830753/files/CryoET_Synaptic_Vesicle.zip?download=1"
curl -L -o placenta/dataset.zip "https://zenodo.org/records/24831145/files/dataset.zip?download=1"
for f in data.zip data.csv key.csv labels.csv data_preview.png; do curl -L -o fibsem/$f "https://zenodo.org/records/24786597/files/$f?download=1"; done
```
