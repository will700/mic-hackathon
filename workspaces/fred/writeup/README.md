# The two-page write-up: a full draft

_2026-12-17, 21:15, Fred with Claude. Status: draft for Giorgia and Will, who own the write-up. Not handed in._

`summary.pdf` is the two-page summary the submission form asks for (2 pages at most), made from `summary.tex`. It is exactly two pages.

- **Where the content comes from:** every number is one already checked in the public README and its evidence page (`workspaces/yoel/public/files/README.md`, `files/evidence/README.md`), worded as "Get these right" in `docs/notes/2026-12-17-video-script.md` allows. Nothing new was measured. Change a number in its own note first, then here.
- **Still to do before it is handed in:** put in the video link (the red `[VIDEO LINK]` at the top: change `\videolink` in `summary.tex`); the Valency sentence now says "checked with Valency MCP" (17 Dec, 22:29), and Giorgia may sharpen it; all four to confirm the line in section 7 about what was done before the opening session.
- **To build it:** `pdflatex summary.tex`, twice. It uses only `geometry`, `graphicx`, `booktabs`, `tabularx`, `array`, `xcolor` and `hyperref`, so a small TeX install is enough. On Fred's laptop use `C:\texlive\2025\bin\windows\pdflatex.exe`: the MiKTeX one stops to ask for a package and never comes back.
- **To move it to a Google Doc instead:** copy the text from the PDF; the picture is `result.jpg` (the app's `shared/app/mask_inbox/docs/result.webp` as a JPEG).
- **The picture** is a dev image, not one of the 37 held-back ones.
