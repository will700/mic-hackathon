# Final submission checklist: filling in the links and publishing

_2026-12-17, Yoel. Status: `submission` branch is pushed (`59e94320`) and the browser demo is live at https://try-grounded.vercel.app. Only the video link, summary link, and making the repo public remain._

> [!CAUTION]
> **DO NOT SUBMIT OR MAKE THE REPO PUBLIC YET!**
> The `submission` branch `README.md` currently contains literal placeholders:
> `Watch the video at [VIDEO LINK] and read the two-page summary at [SUMMARY LINK].`
> **Will, Fred, or Giorgia (or any of your agents) MUST complete steps 1–4 below before submitting.**

## Required final steps (anyone can run steps 1–2; Will runs steps 3–4)

### 1. Fill in `VIDEO` and `SUMMARY` on `main`
Open `workspaces/yoel/public/build.py` (lines 16–17) and replace `None` with the final public URLs:

```python
DEMO = "https://try-grounded.vercel.app"
VIDEO = "https://..."    # <-- final YouTube / public video URL
SUMMARY = "https://..."  # <-- final public 2-page summary URL
```

Commit and push that edit to `main`:
```sh
git add workspaces/yoel/public/build.py
git commit -m "submission: fill in final video and summary links"
git pull --rebase --autostash origin main && git push origin HEAD:main
```

### 2. Rebuild and push the `submission` branch (~15 seconds)
Run from a clean checkout/worktree that is up to date with `origin/main` (use a fresh `/tmp/...` folder name each time):

```sh
git pull --rebase origin main
uv run workspaces/yoel/public/build.py /tmp/public-final --branch
git push origin submission
```

**Verify before continuing:**
- The build output does **NOT** print `WARNING — DO NOT SUBMIT YET` or `STILL TO FILL IN`.
- Open the `submission` branch `README.md` on GitHub and confirm both the video link and summary link work while logged out.

### 3. Flip the default branch to `submission` (Will only — repo owner)
GitHub -> **Settings** -> **General** -> **Default branch** -> switch to **`submission`**.
Do this **before** step 4 so judges land on the clean `submission` branch first (all experiments and history remain intact on `main`).

### 4. Make the repository public (Will only, after everyone's yes)
GitHub -> **Settings** -> **General** -> bottom of page -> **Change visibility** -> **Public**.

### 5. Final smoke test as a stranger (anybody)
Open `https://github.com/will700/mic-hackathon` in a private/incognito browser window (logged out):
0. Delete the GitHub release `video-media` (working files of the video, they would confuse the judges), after the final video is on YouTube: `gh release delete video-media --cleanup-tag --yes`.
1. Confirm the `submission` README shows live Demo, Video, and Summary links (no `[... LINK]` placeholders).
2. Copy the first `uvx ... grounded demo` command from the README into a terminal and confirm it launches cleanly without GitHub auth.

---

## How `build.py` works
`build.py` copies the files listed in `KEEP` from the current `HEAD` commit of `main`, overlays `workspaces/yoel/public/files/`, rewrites internal notes links, checks all URLs and CSV formats, and writes a merge commit onto `submission` (never force-push `submission`). To edit the public README prose, edit `workspaces/yoel/public/files/README.md` on `main` and re-run step 2.

**For teammates' agents:** keep working on `main` and pushing to it. A fresh clone after step 3 starts on `submission`, so run `git switch main` to continue development.
