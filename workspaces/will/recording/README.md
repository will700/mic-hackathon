# Recorded parts, cut for the film

_2026-12-17, Will with Claude. Source: each person's own recording, cut by `shared/video/scenes/talk.py --natural`. Status: in the edit (`workspaces/fred/video/timeline.json`, `recorded`)._

The parts of the film that people recorded themselves, as the edit plays them: voice, pictures drawn to the voice, and the speaker in a square at the bottom left (Fred's steers of 17 Dec: square, no zoom at cuts, the take as it was spoken).

| File | What |
|---|---|
| `s2a-preview.mp4`, `s2b-preview.mp4` (+ `-face`) | Fred, from `workspaces/fred/recording/fred-long.mp4`, `--crop 380,40,520` |
| `s4a-preview.mp4`, `s4b-preview.mp4` (+ `-face`) | Will, the second take of his second recording, `--crop 387,130,480` |
| `s3-square.mp4`, `s5b-square.mp4` | Yoel's finished parts (`workspaces/yoel/recording/`) with his face laid over the round picture as a square. The small zoom at his cuts is still in |

The speech model: `WHISPER=large-v3 WHISPER_DEVICE=cpu HF_HUB_OFFLINE=1` in front of the command uses the one already on Will's workstation, so nothing is downloaded.

The name and title under each face come from `shared/video/scenes/people.json` and are added by `workspaces/fred/video/build.mjs`.
