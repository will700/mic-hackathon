# Digital twins page and the hackathon site, re-checked on 15 Dec

_2026-12-15, Will. Source: Will's Claude had a sub-agent crawl
https://kaliningroup.github.io/mic_hackathon_3/digital_twins/ and the site's home, awards, agenda, organiser Q&A,
sponsors and API-credits pages, plus each twin's site. Status: read once on 15 Dec around 13:00 UK. Not read: the
Sites, Resources, Beyond Hackathon and About pages, the Tally credit form, EDMORE's cookbook pages, and most of the
Virtual SEM page (its 600k characters were truncated)._

**Summary:** none of the four digital twins makes cryoET, FIB-SEM, CT or segmentation data, so they do nothing
directly for 1.8. The useful news is elsewhere: this year's submission format is now published, and Anthropic has
three awards, one of them for agent-driven instrument projects.

## What matters for winning 1.8

- **The twins don't help 1.8 directly.** No twin outputs segmentation masks or label ground truth for our modalities.
  They all simulate TEM, STEM, SEM or SPM, so don't spend time on them for 1.8.
- **There is no digital-twin prize or rule.** The only twin-related text is in the organiser Q&A, where computational
  models like digital twins are "welcome" as datasets.
- **Submission (agenda page):** final submissions are due **17 Dec, 11:59 PM US Eastern (05:00 UK on 18 Dec)**.
  Each entry needs a "~2-minute video about the project", a "1-2-page summary (Google docs preferred)" and "Code –
  GitHub link or shared drive folder". The page also says "Submission procedure will be updated soon", so check it
  again on 17 Dec.
- **Judging (organiser Q&A, verbatim):** "Submissions are judged by a multi-person panel using a non-disclosed rubric
  focused on domain understanding, physical significance, and solution robustness." For us that means explaining *why*
  a quality score tracks real segmentation errors in these samples (membranes, vesicles, villi), not just reporting a
  correlation.
- **Anthropic awards:** "Overall Winner, Overall Runner-up, and The best agent-driven instrument project", paid in
  Claude API credits. A 1.8 entry could aim at the first two. The agent prize would need an agent that acts, for
  example one that flags bad segmentations and picks which to redo.
- **Sponsor prizes that 1.8 could plausibly get** (awards page): Quantum Design Overall Winner $7,000, Covalent $5,000,
  NTT DATA $5,000 (category TBA), Theia "Outstanding application of AI to microscopy" $1,000, DECTRIS $1,000, JEOL
  $1,000, MSA best student team $500 plus conference registration, popular-vote poster (TBA), and Blue Scientific
  £500 for the best solution at the University of Sheffield, which only counts if we are registered at that site
  [?] Will. The rest are AFM/SPM-specific (Oxford Instruments $4,000, Nanosurf, Park), for the Valency MCP, or for
  other regions.
- **Compute:** none is provided. The organisers expect Google Colab and are "exploring" cloud sponsorship (not
  confirmed). Claude credits: one request per team via https://tally.so/r/J12BPr; the page gives no amount or
  deadline.
- **Timeline:** judging runs 18 Dec to January 2027. Prizes are announced about 2 to 3 weeks after the deadline.

## The four twins, for reference

| Twin | Who | Simulates | Access | Notes |
|---|---|---|---|---|
| DTMicroscope | UTK / pycroscopy | "SPM and STEM" per the page | Public MIT repo, https://github.com/pycroscopy/DTMicroscope, notebooks in `notebooks/` | README is empty; read the notebooks to learn the API |
| TEM-view ("Seeing with Electrons") | Roberto dos Reis, Northwestern | TEM, STEM, 4D-STEM, EDS, EELS, holography; fixed specimens including apoferritin and lipid vesicles in ice | In the browser: https://advanced-em.github.io/TEM-view/ (guides under `/docs/guides/`); exports an HPC bundle that writes `results/result.npz` | Says "absolute intensities are illustrative"; challenges 2.5, 2.9 and others |
| EDMORE | Meng Zhao, Manish Kumar, Christoph Koch, Humboldt Berlin | TEM (Titan 300 or Talos F200X) and SEM (ZEISS GeminiSEM 500) | Desktop app for macOS and Windows (Linux untested): https://github.com/ben-mengz/EDMORE/releases/tag/v0.4.0. Python: `TemMicroscopeClient().connect("127.0.0.1", 7524)`; SEM via `sem_twin.client.Dispatch("CZ.EMApiCtrl.1", port=8300)` | `twin.metrics` returns the true misalignment as JSON; challenge 2.4 |
| Virtual SEM Simulator | Diogo Aguiam, Joana D. Santos, INL | Field-emission SEM: four detectors, seeded specimens, a defect hunt | In the browser: https://virtual-sem-hackathon.bracara-photonics.com/ | Being extended with "hidden ground truth" and automated scoring for AI operators; physics "not calibrated to a specific instrument" |

Inconsistencies in the sources: EDMORE's home page says Talos F200X while its docs say Titan 300 by default. The
twins page calls TEM-view "a real transmission electron microscope", but it is a simulation.
