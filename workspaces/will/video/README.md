# Will's video pictures

Pictures and clips for the video (script: `docs/notes/2026-12-17-video-script.md`; plan and the list of clips: `docs/notes/2026-12-17-video-production-plan.md`).
Everything is written to `data/_work/video/` on Will's workstation, not to git, and leaves it only with Will's yes.

- `clips.py` + `look.py`: animated clips on a white page in the tool's font and colours, from real data and numbers. `uv run clips.py [NAME ...]`. 20 clips, from `1a_captions` (transparent PNGs) to `5c_end_card`; the list is in the production plan note.
- `beauty.py`: 3D shots of vesicles and placenta (`--bg white` for a white page).
- `render3d.py`: first 3D drafts, superseded. `experiments_timeline.py`: the experiment dots as one still.

**Dead end (17 Dec):** the local humaniser (Smaug-Humanizer through Ollama, the `humanize` command on Will's workstation) does not suit on-screen text. On the 19 sentence-like labels of `clips.py` it gave them back unchanged, or added facts that are not ours (a "seed milling" reading, Kaggle links) and switched to Polish or Georgian. The labels stay as written; use it, if at all, on paragraphs of 100+ words and check every number.
