# Visual Mysteries — Human Eyes vs. AI (Lamella)

_2026-12-16, Fred. Status: ready to use._

A zero-jargon interactive web page built on top of the team's newest judge (`workspaces/yoel/judge-audit/judge_v6.py:judge_v6`).
It takes the **10 remaining milling sequences** where Judge v6 still misses on Fred's `look` half (65 images, 21 sequences) and builds **two versions** of the **12 blind visual puzzles**:
- **Live team version:** `shared/explorer/web/puzzles/index.html` (~25 KB, reads existing `/data/fibsem/` assets at https://seg-explorer.vercel.app/puzzles/ once deployed, or `http://localhost:8018/puzzles/` via `shared/explorer/serve.py`).
- **Offline single file:** `site/index.html` (git-ignored — double-click `open_puzzles.bat` with no server).

Shared team scorecard & clues home: `docs/notes/2026-12-16-human-vs-ai-lamella-puzzles.md`.

## How the Human + AI loop works

1. **Blind pick (Step 1):** Each puzzle zooms straight to the biggest spot where the human-proofread mask and Judge v6's wrong pick disagree, shuffled as **Option A** and **Option B** with flicker (`A ↔ B`), outline-only, dark-boost, and pixel hover labels.
2. **Reveal & plain-English clue (Step 2):** Immediately reveals whether human eyes beat the AI, explains in plain English what fooled the AI, and records 1–2 quick visual clues + a 1-sentence note.
3. **Export & translate:** Clicking **Finish & Export** copies a compact report (including blind human accuracy — real human validation data for the team) back into chat so the AI can turn multi-sequence visual clues into simple, generalizable code rules and test them cleanly on `look`, then once on the untouched `check` half (`n = 67`, 21 sequences).

## Anti-leakage guarantee

`build_puzzles.py` hard-asserts that **100% of images come strictly from Fred's `look` half** (`workspaces/fred/failures/split.csv`, 65 images / 21 sequences). Zero images from `check` (67) or the locked team `holdout` (37) ever enter the script or output HTML.

## Rebuild / open

- **Open:** double-click `open_puzzles.bat` (or open `site/index.html` directly in any browser).
- **Rebuild:** `C:\Users\Fred\anaconda3\python.exe workspaces/fred/visual-puzzles/build_puzzles.py`
- **Local pilot (`look` half only):** `pilot_clues.py`
- **Workstation compute jobs (queued for Will in `shared/compute/requests/`):**
  - `ws_fullres_clues.py` (`fred-human-clues-fullres.req`): full-res label-free Judge v7 sweep born from Fred's 8/10 blind wins.
  - `ws_gpu_ttt_lamella.py` (`fred-gpu-ttt-lamella.req`): zero-GT GPU test-time per-image dilated CNN + CoordConv (`TTT-CNN`).
- `site/`, `out_fullres/`, `out_gpu_ttt/`, and `answers*.json` are git-ignored so no dataset images are ever committed.
