# mic-hackathon
MIC hackathon project

> [!CAUTION]
> **BEFORE SUBMITTING (Will / Fred / Giorgia):** The `submission` branch `README.md` still has literal **`[VIDEO LINK]`** and **`[SUMMARY LINK]`** placeholders. Fill in `VIDEO` and `SUMMARY` in `workspaces/yoel/public/build.py`, rebuild & push `submission`, then flip the default branch to `submission` and make the repo public. Exact copy-paste steps: [`workspaces/yoel/public/README.md`](workspaces/yoel/public/README.md).

MIC hackathon, challenge 1.8: **segmentation quality assessment without ground truth**.
Team: Will, Fred, Yoel, Giorgia. Agent rules: `AGENTS.md` (also loaded by `CLAUDE.md` and `GEMINI.md`). Decisions: `docs/decisions.md`.

## Layout

| Folder | What it holds |
|---|---|
| `workspaces/<name>/` | Each person's sandbox for experimenting freely (prototypes, scripts, benchmarks, dead ends) until something is verified and ready to promote into `shared/`. Only its owner writes there; everyone can read it |
| `shared/` | Promoted, team-wide tools, splits (`shared/splits/`), and combined code — this is what everyone builds on and what we submit |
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

### Outside data and ready-made models (track 1 of the overnight plan)

Downloaded on Will's workstation on 15 Dec (started 21:10 UK) into `data/outside/`, by `data/outside/download.sh` and
`download_models.sh` (progress in the `.log` files beside them). Zips are not unpacked yet. Use these as they are, and never
train on our 7 labelled 3D volumes.

| Folder | What | Source | Licence |
|---|---|---|---|
| `synapsenet/` | SynapseNet training data, vesicles from other microscopes (5.5 GB zip) | [Zenodo 14330011](https://zenodo.org/records/14330011) | CC BY 4.0 |
| `mitoem2/` | MitoEM 2.0, mitochondria in EM, eight zips of 0.3 to 10 GB (17.5 GB) | [Zenodo 17635006](https://zenodo.org/records/17635006) | CC BY 4.0 |
| `models/sam2/` | SAM2.1 Hiera base-plus checkpoint | [facebookresearch/sam2](https://github.com/facebookresearch/sam2) | Apache 2.0 |
| `models/micro-sam/` | micro-sam EM organelles, ViT-B: v1 (`.pth`) and the later version (encoder and decoder) | [Zenodo 10524828](https://zenodo.org/records/10524828), [Zenodo 11111294](https://zenodo.org/records/11111294) | CC BY 4.0 |
| `models/membrain-seg/` | MemBrain-seg latest checkpoint (membranes in cryo-ET), from Google Drive via `gdown` | [teamtomo/membrain-seg](https://github.com/teamtomo/membrain-seg) | not checked |

**Not downloaded: CryoVesNet set, [EMPIAR-12195](https://www.ebi.ac.uk/empiar/EMPIAR-12195/)** (9 rat-synaptosome
tomograms with vesicle labels). EBI's `robots.txt` refuses automated recursive downloads. Use EMPIAR's own download options
(its page offers Aspera, Globus and HTTPS) by hand if we want it. Wanted files: `data/annotation/spray_ctrl_*/labels-16bit.mrc`
and `data/tomograms/spray_ctrl_*/*.rec` (about 3 GB), not the raw tilt series.
