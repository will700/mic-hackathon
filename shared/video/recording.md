# Record your face while your clip plays

_17 Dec 2026, Yoel with Claude. Status: the page is tested in Chrome on a Mac. Yoel records with it today._

Open **[teleprompter.html](teleprompter.html)** by double-clicking it in your copy of the repo (GitHub only shows its code). It counts 3, 2, 1, then shows your words big at the top, the next phrase in grey, and your clip under them. The words are at the top so that your eyes stay near the camera.

## Set it up

1. Copy your lines from `docs/notes/2026-12-17-video-script.md` and paste them in.
2. Pick your clip, if you have one. Yoel's is `workspaces/yoel/part3-film/yoel-part3.mp4`.
3. Look at the words per second. Over 3 sounds rushed, so cut a few words.
4. If a phrase comes too early or too late, give each phrase its own line with the second it starts:

```
0 So this is the actual tool.
1.9 It checks every mask you give it.
4.3 Good ones get accepted, bad ones rejected,
```

## Record

1. Start your camera app first, then press Start on the page. On Windows the Camera app is enough. In OBS, hide the screen capture and let the camera fill the frame (click the camera, then Cmd+F or Ctrl+F). Otherwise your face is a few pixels in a corner.
2. Check that the sound moves when you talk, and that writing on your clothes is not mirrored.
3. Look at the camera, with the light in front of you. Leave space around your head, as it gets cut to a circle.
4. Clap once when the countdown ends, so that the sound is easy to line up with the clip.
5. Do two or three takes in one recording. After a mistake, stop for a second and say the whole sentence again.
6. Record five quiet seconds at the end. They help to remove noise.

**Afterwards:** `uv run shared/video/scenes/voice.py RECORDING YOURNAME` cuts it into sentences and puts them in the film. See "Put in our own voices" in [scenes/README.md](scenes/README.md).

Don't chase the words if you fall behind. The clip can be cut to your voice, not the other way round.

## If you want it as a video file

Yoel's version is a film with the words in it, for playing in any player: `node render.mjs FILM out.mp4 --words` in `workspaces/yoel/part3-film/`. That only works for films made there. For all others, use the page.
