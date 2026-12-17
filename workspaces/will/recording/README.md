# Recorded parts, cut for the film

_2026-12-17, Will with Claude. Source: each person's own recording, cut by `shared/video/scenes/talk.py --natural`. Status: in the edit (`workspaces/fred/video/timeline.json`, `recorded`)._

The parts of the film that people recorded themselves, as the edit plays them: voice, pictures drawn to the voice, and the speaker in a square at the bottom left (Fred's steers of 17 Dec: square, no zoom at cuts, the take as it was spoken).

| File | What |
|---|---|
| `s2a-preview.mp4`, `s2b-preview.mp4` (+ `-face`) | Fred, from `workspaces/fred/recording/fred-long.mp4`, `--crop 338,0,645` |
| `s4a-preview.mp4`, `s4b-preview.mp4` (+ `-face`) | Will, the third (last) take of his second recording, 63.9 to 93.3 s of it, `--crop 352,93,538` (Will, 17 Dec: the later takes are better; he says "modes" and "best of all masks") |
| `s1b-preview.mp4`, `s1c-preview.mp4`, `s5c-preview.mp4` (+ `-face`) | Giorgia, the last take of her recording (three takes, 116 s), `--crop 248,0,700`. The end card (`s5c`) with `--tail 1.4`, so it stays up after her last word |
| `s1a-names.mp4` | The opening: four cards, each face coming in as that person says their name. Made by `shared/video/scenes/names.py`; the names are at 80.6 s of Giorgia's recording, 2.1 s of `fred-short.mp4`, 94.1 s of Will's second recording and 5.7 s of `yoel-raw.mp4` |
| `s3-square.mp4`, `s5b-square.mp4` | Yoel's finished parts (`workspaces/yoel/recording/`) with his face laid over the round picture as a square. Cut closer (`crop=480:480:45:53` of `s3-face.mp4`, `526:526:40:18` of `s5b-face.mp4`). The small zoom at his cuts is still in |

Every head takes up about half the height of its square (Will, 17 Dec): that is what the crops above are set for. Where a long pause was cut out of a take, the two pictures of the face melt into each other for 0.2 s (Will, 17 Dec, 'a couple of little skips'); Yoel's finished parts keep their own cuts.

**A sliver of sound played twice where one take became two parts (found and mended 17 Dec, 22:00):** the speech model's word times are a few tenths of a second off, so the end of `s1b`, `s2a` and `s4a` and the start of the part after each shared the tail of a word. `talk.py` now ends and starts each part in the middle of the silence between the sentences. `python3 workspaces/will/video/repeats.py FILM.mp4` lists any sound that plays twice within two seconds; on the film it now finds only Giorgia's "2D ... 3D", which she says twice.

**A face that went on into the next sentence without sound (mended 17 Dec, 22:15):** each part holds 0.45 s after its last word, and the picture of the face ran on through it, so at the end of `s1b`, `s2a` and `s4a` the speaker was seen starting the next sentence. The face now runs on only while the speaker is silent and then holds.

The speech model: `WHISPER=large-v3 WHISPER_DEVICE=cpu HF_HUB_OFFLINE=1` in front of the command uses the one already on Will's workstation, so nothing is downloaded.

The name and title under each face come from `shared/video/scenes/people.json` and are added by `workspaces/fred/video/build.mjs`.

**The uncut takes of Fred and Yoel are not in the repository since 17 Dec, 22:35** (taken out of the history before it went public). On Will's workstation they are in `data/_work/video-takes/`; copy them back to `workspaces/fred/recording/` and `workspaces/yoel/recording/` before running `names.py`, `talk.py` or `yoel_soft.py` again.
