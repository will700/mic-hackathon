# Digital twins page and the hackathon site, re-checked on 15 Dec

_2026-12-15, Will. Source: Will's Claude had a sub-agent crawl
https://kaliningroup.github.io/mic_hackathon_3/digital_twins/ and the site's home, awards, agenda, organiser Q&A,
sponsors and API-credits pages, plus each twin's site. Status: read once on 15 Dec around 13:00 UK. A second pass
the same day read about 80k characters of the Virtual SEM page. The rest of its ~600k characters is mostly inline
image data. Not read: the Tally credit form, EDMORE's cookbook pages, and the Virtual SEM's Docs and Leaderboard,
whose links are not in the page text. Open them in a browser if needed._

**Summary:** none of the four digital twins makes cryoET, FIB-SEM, CT or segmentation data, so they do nothing
directly for 1.8. The event facts from the same
re-read (submission, prizes, compute, timeline) are in `2026-11-30-event-rules-judging-past-winners.md`.

## What matters for winning 1.8

- **The twins don't help 1.8 directly.** No twin outputs segmentation masks or label ground truth for our modalities.
  They all simulate TEM, STEM, SEM or SPM, so don't spend time on them for 1.8.
- **There is no digital-twin prize or rule.** The only twin-related text is in the organiser Q&A, where computational
  models like digital twins are "welcome" as datasets.
- **What the judging rubric means for us** (the rubric is in the event note): explaining *why*
  a quality score tracks real segmentation errors in these samples (membranes, vesicles, villi), not just reporting a
  correlation.
- **Anthropic awards:** a 1.8 entry could aim at overall winner or runner-up. The agent prize would need an agent that acts, for
  example one that flags bad segmentations and picks which to redo.
- **Sponsor prizes 1.8 could plausibly get:** Quantum Design, Covalent, NTT DATA, Theia, DECTRIS, JEOL, MSA best
  student team and the popular-vote poster.

## The four twins, for reference

| Twin | Who | Simulates | Access | Notes |
|---|---|---|---|---|
| DTMicroscope | UTK / pycroscopy | "SPM and STEM" per the page | Public MIT repo, https://github.com/pycroscopy/DTMicroscope, notebooks in `notebooks/` | README is empty; read the notebooks to learn the API |
| TEM-view ("Seeing with Electrons") | Roberto dos Reis, Northwestern | TEM, STEM, 4D-STEM, EDS, EELS, holography; fixed specimens including apoferritin and lipid vesicles in ice | In the browser: https://advanced-em.github.io/TEM-view/ (guides under `/docs/guides/`); exports an HPC bundle that writes `results/result.npz` | Says "absolute intensities are illustrative"; challenges 2.5, 2.9 and others |
| EDMORE | Meng Zhao, Manish Kumar, Christoph Koch, Humboldt Berlin | TEM (Titan 300 or Talos F200X) and SEM (ZEISS GeminiSEM 500) | Desktop app for macOS and Windows (Linux untested): https://github.com/ben-mengz/EDMORE/releases/tag/v0.4.0. Python: `TemMicroscopeClient().connect("127.0.0.1", 7524)`; SEM via `sem_twin.client.Dispatch("CZ.EMApiCtrl.1", port=8300)` | `twin.metrics` returns the true misalignment as JSON; challenge 2.4 |
| Virtual SEM Simulator | Diogo Aguiam, Joana D. Santos, INL | Field-emission SEM: four detectors, seeded specimens, a defect hunt | In the browser: https://virtual-sem-hackathon.bracara-photonics.com/ | Being extended with "hidden ground truth" and automated scoring for AI operators; physics "not calibrated to a specific instrument". The second pass found no API, Python client, scoring rules or label export, only "Leaderboard" and "Docs" buttons and a "Connect to a server" dialog. Everything runs in the browser, and captures are saved locally. Version is v1.15.0 in the header and 1.14.0 under About |

Inconsistencies in the sources: EDMORE's home page says Talos F200X while its docs say Titan 300 by default. The
twins page calls TEM-view "a real transmission electron microscope", but it is a simulation.
