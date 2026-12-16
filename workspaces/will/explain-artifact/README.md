# The Explain tab as a claude.ai artifact

16 Dec 2026, Will with Claude. Status: made and checked; private to Will until he shares it from its page.

A stand-alone copy of the explorer's Explain tab (`shared/explorer/web/`, section by section, all diagrams, pictures and clips),
for reading or sharing without waiting for a deploy of https://seg-explorer.vercel.app.

- **Link:** https://claude.ai/artifact/5Yv3T46JZ8jc6Zcc4KKCfw (slug `24d94cc9-22c0-4d2e-aeee-2366b8c4346e`).
- **It is a copy, not the home.** Words and numbers are still changed in `shared/explorer/web/explain.json`; the artifact shows the
  tab as it was on `main` at 20:58 UTC on 16 Dec and does not follow later changes by itself.
- **To update it:** `python3 workspaces/will/explain-artifact/build.py`, then put the files of `dist/` (not in git) on the artifact
  again with the artifact tool's publish-from-files, giving the slug above. `build.py` says at its top what it changes: links
  (`#/explain/<section>` becomes `#<section>`; other tabs go to the live site) and one page that mounts the Explain view alone.
- **Checked:** every section at desktop and phone width in a browser: 57 pictures load, 16 clips present, in-page links valid, no script
  errors, no failed requests. Every file in it comes from git.
