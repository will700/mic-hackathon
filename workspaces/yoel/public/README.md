# The public version: how it is made, and the last steps

_2026-12-17, Yoel with Claude. Status: the script works. The branch `submission` is not pushed yet. `main` stays as it is, and is the log of our work._

`build.py` takes what a judge needs from the current commit of `main`, adds the files in `files/`, rewrites the comments that point at our notes, and checks the result. To change the public README, edit `files/README.md`. The links to the demo, the video and the two pages are at the top of `build.py`. The tool's name comes from the app.

## The last steps, in this order

1. **Build** (Yoel's agent), from a worktree that is level with `origin/main`:
   ```
   git pull --rebase origin main
   uv run workspaces/yoel/public/build.py /tmp/public-1 --branch
   ```
   It stops with a list if something is wrong, and says which links are still to fill in. The folder must be new each time.
2. **Push** (Yoel's agent): `git push origin submission`. Never force: a later build adds a commit, so for a new version do steps 1 and 2 again.
3. **Make it the first thing people see** (Will, only he has the rights): GitHub, Settings, General, Default branch: `submission`.
4. **Make it public** (Will, after everybody's yes): the same page, at the bottom, Change visibility. In this order, so that nobody lands on `main` first.
5. **Try it as a stranger** (anybody): open the repository in a private browser window, and copy the first command from its README into a terminal. It must work without a GitHub login.
6. **Put the demo online** (Yoel's agent, after Yoel's yes): set `PUBLIC = True` in `shared/app/demo/build.py` on `main`, build it, and publish it (`shared/app/demo/README.md`). Write its address into `DEMO` in `build.py`, then steps 1 and 2 again.

**For the team's agents:** keep working on `main` and pushing to it. Nothing there moves. A new clone starts on `submission`, so type `git switch main` in it.
