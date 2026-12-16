# Human Eyes vs. AI: Blind Team Challenge on Judge v6 Lamella Misses

2026-12-16, Fred (for Fred, Will, Yoel and Giorgia). Source: `shared/explorer/web/puzzles/index.html` built by `workspaces/fred/visual-puzzles/build_puzzles.py` from Judge v6 (`workspaces/yoel/judge-audit/judge_v6.py:judge_v6`) strictly on Fred's 65-image `look` half (`workspaces/fred/failures/split.csv`). Status: open for all four teammates to play (~10 min each).

A zero-jargon blind A/B visual game covering all **10 remaining milling sequences** (12 mysteries) where Judge v6 still fails on Fred's `look` half — serving both to discover human-spotted visual clues for the next lamella fix and to collect real blind human validation data (flagged missing in `docs/notes/2026-12-16-expert-review.md`).

## How to play (~10 minutes, works on phone or laptop)

- **Live link (once Yoel's agent runs the deploy request in `AGENTS.md`):** https://seg-explorer.vercel.app/puzzles/
- **Local explorer server (works right now):** `python3 shared/explorer/serve.py`, then open `http://localhost:8018/puzzles/`
- **Offline single file (no server):** run `workspaces/fred/visual-puzzles/build_puzzles.py` and open `workspaces/fred/visual-puzzles/site/index.html`.
- **Anti-leakage check:** all 12 images are strictly inside Fred's `look` half (`half == "look"`, 65 images / 21 sequences); 0 `check` and 0 `holdout` images are included.

## The 12 mysteries (all 10 remaining Judge v6 `look` sequences)

Each card shuffles the human-proofread mask and Judge v6's wrong pick as **Option A** vs **Option B** (6× A, 6× B), auto-zooms to the top spot that fooled Judge v6, and reveals the answer + plain-English confusion only after a blind vote.

| # | Image | Sequence | Bits | AI's wrong pick | Notes |
|---:|---|---|---:|---|---|
| 1 | `img_0022` | `c02` | 8 | `model_2` | Both v5 & v6 missed |
| 2 | `img_0061` | `c02` | 8 | `model_2` | v5 got right; v6 slipped |
| 3 | `img_0066` | `c36` | 8 | `model_3` | Largest diff (0.63%) |
| 4 | `img_0010` | `c09` | 8 | `model_2` | |
| 5 | `img_0097` | `c24` | 8 | `model_2` | Representative of 4 misses in `c24` |
| 6 | `img_0102` | `c43` | 8 | `model_3` | |
| 7 | `img_0043` | `c25` | 8 | `model_2` | |
| 8 | `img_0018` | `c16` | 8 | `model_2` | |
| 9 | `img_0140` | `c52` | 8 | `model_2` | Involves cracks |
| 10 | `img_0107` | `c44` | 8 | `model_1` | Representative of 2 misses in `c44` |
| 11 | `img_0137` | `c20` | 16 | `model_2` | 16-bit dark image |
| 12 | `img_0028` | `c20` | 16 | `model_1` | 16-bit dark image |

## Team results & visual clues

_When you finish, click **Finish & Share → Copy report** and paste it below (or in Slack `#b4` for an agent to add here)._

| Player | Answered | Beat AI | Same as AI | Can't tell | Top visual clues |
|---|---:|---:|---:|---:|---|
| Fred | — | — | — | — | _pending_ |
| Will | — | — | — | — | _pending_ |
| Yoel | — | — | — | — | _pending_ |
| Giorgia | — | — | — | — | _pending_ |
