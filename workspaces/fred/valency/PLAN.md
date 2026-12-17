# Valency session plan: for the Valency MCP prize

_17 Dec 2026, Fred with Claude. Status: ready to run. Valency MCP is added to Fred's T3 Code (`https://mcp.valency.io/`, OAuth sign-in with Google, GitHub or Microsoft); its tools load in a new thread._

The prize is "judged on how well Valency MCP helped your project", and Valency asked teams to "highlight how Bond contributed to your workflow and the impact it had". Until now the repo records only one use (Giorgia found Zenk et al. 2025 with it, 16 Dec). This session uses Valency for real work we need anyway: check every paper the write-up cites, look for prior art we missed, and record what each answer changed.

## Steps (an agent with the Valency tools runs these)

1. `list_sources`: the connection check; note the corpus size and date range.
2. **Check each paper the judge rests on** (section 7 of `docs/notes/2026-12-15-targeted-literature.md`). For each, `search_by_title`, then read the abstract. Does it say what we claim? Correct the claim wherever it does not.
   - Warfield et al. 2004, STAPLE (vesicle vote)
   - Bouix et al. 2007, agreement without truth (3 to 5 masks)
   - Zenk et al. 2025, arXiv 2406.03323 (pairwise agreement best; risk-coverage). Also settle the journal (the note says "Medical Image Analysis 2025" is unchecked)
   - Zhang et al. 2008, CVIU, region uniformity (image fit)
   - Xia et al. 2020, arXiv 2003.08440 (rebuilding the image from the mask)
   - Painchaud et al. 2020, arXiv 2006.08825 (anatomical rules)
   - Clough et al. 2019, arXiv 1910.01877 (topology: pieces and holes)
3. **Prior art: has anyone done what we did?** Run `get_citing_papers` on STAPLE and Zenk 2025, `find_similar_papers` on Zenk 2025, and `semantic_search_papers` for:
   - segmentation quality assessment without ground truth in electron microscopy
   - quality control of cryo-electron tomography segmentation
   - FIB-SEM or lamella segmentation quality
   - ensemble agreement failing when models share errors (correlated errors)
   - ranking candidate segmentations without labels
   Keep the 3 to 5 closest. For each, record whether it changes what we can claim as new.
4. `get_keyword_trends` for "segmentation quality without ground truth": optional, one sentence for "why it matters".
5. **Write it up.**
   - `docs/notes/2026-12-17-how-we-used-valency.md`: each question, what Valency returned (title, year, link), and what it changed, with corrected claims named.
   - Two or three concrete sentences in `workspaces/fred/writeup/summary.tex` ("How we got there" and section 7), keeping to two pages.
   - In the ticklist, tick the Valency boxes, then hand Will the film question: is "Using Valency, we reviewed forty methods" now fair, or should it say "checked with Valency"?
   - Public repo: ask Fred before adding the page to `PLACES` in `workspaces/yoel/public/build.py` and a row in `workspaces/yoel/public/files/README.md`.

**Honesty rule:** say only what Valency actually did. The survey of 40 methods (15 Dec) was built with web search; this session checked and extended it with Valency.
