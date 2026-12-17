# Will's video pictures

Pictures and clips for the video (script: `docs/notes/2026-12-17-video-script.md`; plan and the list of clips: `docs/notes/2026-12-17-video-production-plan.md`).
Everything is written to `data/_work/video/` on Will's workstation, not to git, and leaves it only with Will's yes.

- `clips.py` + `look.py`: animated clips on a white page in the tool's font and colours, from real data and numbers. `uv run clips.py [NAME ...]`. 20 clips, from `1a_captions` (transparent PNGs) to `5c_end_card`; the list is in the production plan note.
- `method_scene.py` + `manim_assets.py`: the method in pictures, made with Manim (24 s, `2a_method_manim`): real masks of dev image img_0146, the three questions, judge v7's order (A, C, B: also their true order), its error map and its verdict. Its steps are the lamella rule (best image fit first, in pieces behind, the rest by agreement), not three scores. Manim is in the conda env `manim` on Will's workstation (`~/anaconda3/envs/manim/bin/manim`); pip could not build it here (no Cairo or Pango headers). Commands at the top of `method_scene.py`.
- `techniques_scene.py`: the search in pictures (Manim, 13 s, `2a_techniques_manim`): the 40 techniques as papers coloured by family, the 219 logged experiments as dots over three days, all gather into the Grounded logo: one judge, no neural network. The 42 'dropped' are not shown: that status also counts crashed runs.
- `cand3d.py`: 3D pictures of every candidate mask of CryoET020 (8) and WL011 (10, a 200-voxel corner), same camera each, for `data_candidates`. The placenta ones show the squares and discs cut into some masks, which a slice hides. Vesicles and placenta are shown in 3D everywhere now (`data_cards`, `1c_three_datasets`, `4b_3d_order` play the `beauty.py` turntables).
- `collect.py`: puts every clip and still into one folder, `data/_work/video/for-edit/`, in script order with an `INDEX.md`. Run it again after any change.
- **Style (Will, 17 Dec):** few words on screen, and a picture instead of text wherever one will do; the voice says the rest. White page. Each clip with many words has a lean video version and a figure version for the write-up (`2a_judge_v7` and `fig_judge_v7`: judge v7, one rule per object; `2a_architecture` is the older three-questions picture, retired).
- `clips.py` part 4: `4_scores_explained` (what corrected-first and the order score mean, on img_0146 and CryoET020) and `4_judge_progress` (night 1 -> v5 -> v6 -> v7 on each object, 68% on 37 new lamella images).
- `beauty.py`: 3D shots of vesicles and placenta (`--bg white` for a white page).
- `render3d.py`: first 3D drafts, superseded. `experiments_timeline.py`: the experiment dots as one still.

**Dead end (17 Dec):** the local humaniser (Smaug-Humanizer through Ollama, the `humanize` command on Will's workstation) does not suit on-screen text. On the 19 sentence-like labels of `clips.py` it gave them back unchanged, or added facts that are not ours (a "seed milling" reading, Kaggle links) and switched to Polish or Georgian. The labels stay as written; use it, if at all, on paragraphs of 100+ words and check every number.
