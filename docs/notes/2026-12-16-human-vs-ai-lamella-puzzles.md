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

| Player | Answered | Beat AI | Same as AI | Can't tell | 8-bit (of 10) | 16-bit (of 2) | Top visual clues |
|---|---:|---:|---:|---:|---:|---:|---|
| **Fred** | **12/12** | **8 (67%)** | 4 (33%) | 0 | **8/10 (80%)** | 0/2 (0%) | Clear edge/line in photo (5×), real crack inside slab (1×), weird bump/jaggy bite (1×) |
| Will | — | — | — | — | — | — | _pending_ |
| Yoel | — | — | — | — | — | — | _pending_ |
| Giorgia | — | — | — | — | — | — | _pending_ |

### Fred's detailed blind review (16 Dec, 18:18 UTC)

- **Headline finding:** On the hardest cases where our best label-free judge (Judge v6) fails, blind human eyes beat Judge v6 on **8/10 (80%) of 8-bit misses** (covering 8 distinct milling sequences) and **0/2 on 16-bit `c20`** (confirming `c20` is near/past the human visual ceiling, while 8-bit misses are largely solvable!).
- **Mystery 1 (`img_0022`, `c02`, 8-bit, AI picked `model_2`):** **HUMAN BEAT AI** — Clear edge / line in photo: *"boundary of the mask diverges away from the clear visual boundary at the bottom; human brain continues that line and sees the mask isn't parallel."*
- **Mystery 2 (`img_0061`, `c02`, 8-bit, AI picked `model_2`):** **HUMAN BEAT AI** — *"brain prioritises matching the vacuum to the edge of the vacuum over the platinum cap, as the Pt boundary seems less defined, whereas the vacuum boundary is very clearly defined by the visual line."*
- **Mystery 3 (`img_0066`, `c36`, 8-bit, AI picked `model_3`):** **HUMAN BEAT AI** — Real crack inside slab: *"crack in the wrong option clearly isn't long enough; can see in the image that the crack extends further into the material."*
- **Mystery 4 (`img_0010`, `c09`, 8-bit, AI picked `model_2`):** **HUMAN BEAT AI** — Weird bump/jaggy + Clear edge: *"lamella–platinum boundary is clearly straight, whereas the mask has a jagged edge; lamella–background boundary overshoots the visual line."*
- **Mystery 5 (`img_0097`, `c24`, 8-bit, AI picked `model_2`):** **HUMAN BEAT AI** — Clear edge/line: *"bottom part is clearly vacuum; faint line in the blackness, and that segment is not as bright as the background adjacent to it (to the right)."*
- **Mystery 6 (`img_0102`, `c43`, 8-bit, AI picked `model_3`):** **SAME AS AI** — *"the bottom right part."*
- **Mystery 7 (`img_0043`, `c25`, 8-bit, AI picked `model_2`):** **HUMAN BEAT AI** — Clear edge/line: *"lamella slab mask in the incorrect version is leaking onto the right."*
- **Mystery 8 (`img_0018`, `c16`, 8-bit, AI picked `model_2`):** **HUMAN BEAT AI** — *"vacuum line on the bottom did not accurately cover the edge of the background."*
- **Mystery 9 (`img_0140`, `c52`, 8-bit, AI picked `model_2`):** **HUMAN BEAT AI** — Clear edge/line: *"right side of vacuum mask on lower section: wrong mask sees a gradient change in intensity and expands vacuum, whereas vacuum should be one uniform intensity."*
- **Mystery 10 (`img_0107`, `c44`, 8-bit, AI picked `model_1`):** **SAME AS AI** — *"thought the correct one would have smoother boundaries, was wrong."*
- **Mystery 11 (`img_0137`, `c20`, 16-bit, AI picked `model_2`):** **SAME AS AI**
- **Mystery 12 (`img_0028`, `c20`, 16-bit, AI picked `model_1`):** **SAME AS AI**

### Forensic findings & workstation compute tests queued from Fred's clues (16 Dec, 18:30 UTC)

Forensic inspection of Fred's 8 blind human wins revealed **two major structural blind spots in Judge v6**:
1. **Unbounded Mahalanobis explosion + residual `-6B` crack cliff:** Judge v6's raw Gaussian log-posterior produces score gaps of `35,000–102,000` points on ~0.3% pixel diffs (`img_0022`: 35k, `img_0097`: 103k, `img_0066`: 34k) and still triggers a `-6B` crack penalty on `img_0140` (`< 20` pixels with `>= 3/4` masks). This 100× scale explosion completely drowns out boundary and physical cues.
2. **Full-resolution disputed Vacuum-border edge alignment ranks `proofread` #1 on 4/8 of Judge v6's misses** (`img_0022`, `img_0061`, `img_0066`, `img_0010` — directly validating Fred's Mystery 2 observation: *"my brain prioritises matching the vacuum to the edge of the vacuum over the platinum cap"*).
3. **Local pilot (`workspaces/fred/visual-puzzles/pilot_clues.py`, strictly `look` half n=65):** adding finer scale (`sigma=1`) lifted Judge v6 on `look` from `67.7% → 69.2%` img (`60.9% → 62.4%` seq; 8-bit `58.1% → 60.7%` seq); and fixing Mahalanobis + crack cliff (`Student-t ν=5` + bounded crack + full-res disputed Vacuum/Lamella edges) flipped **2/2** (`0% → 100%`) in the smoke check on `img_0022` & `img_0140`.

**Two workstation compute requests queued for Will (`shared/compute/requests/`):**
1. **`fred-human-clues-fullres.req`** (CPU 16 cores, 32G, 1h — `workspaces/fred/visual-puzzles/ws_fullres_clues.py`): full-resolution (`1536×1024`) label-free sweep testing Student-t Mahalanobis fix, bounded dark-crack prior, full-res disputed Vacuum/Lamella directional edge alignment, Hessian dark-ridge cracks, structure-tensor coherence, Vacuum uniformity, Pt–Lamella straightness, and local annular-ring appearance (`look` → pre-registered top-2 locked `check` half, 0 `holdout`).
2. **`fred-gpu-ttt-lamella.req`** (GPU 24G VRAM, 48G RAM, 2h — `workspaces/fred/visual-puzzles/ws_gpu_ttt_lamella.py`): 100% zero-GT **Test-Time Per-Image Dilated CNN + CoordConv (TTT-CNN)** trained from scratch per image strictly on pure-core agreed pixels — captures sharp boundaries, parallel lines, thin cracks, local adjacent contrast, and uniform vacuum with zero training labels and zero overfitting to `model_1..3` (`look` → pre-registered locked `check` half, 0 `holdout`).
