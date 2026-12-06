# Review round 2: 2026-12-06, commit 333ccd7

Same method as round 1, with a fresh Opus critic that was not told what changed.

**Verdict:** major problems remain. The critic judged the information architecture better than ICPSR's and the
column grids close to IPUMS.

| # | Major problem | Action |
|---|---|---|
| 1 | Raw serialised strings and "(§19)" in the SIH.RD pitfalls | map-side, reported in round 1 to the map session; waits for its fix and a new edition |
| 2 | Code search shows SISCAN's "I210" beside ICD-10's | shared classifications answer alone; other tables wait behind "Show N matches in other code tables"; each row says how it matched (exact, in range, starts with, label) |
| 3 | Linkage periods unreadable; "Viable" beside "0 current" | runs sorted current first, then by verdict and size; a sentence names the best historical run. The period stays as the map holds it until the map has structured run columns |
| 4 | Wide grids open on the wrong datasets, with no hint that they scroll | subject grid ordered by what each dataset records about the subject; a line says the grid scrolls and how to narrow it; the join matrix starts collapsed to systems on a phone |
| 5 | 390 px tables break | code results and linkage runs become labelled stacks below 600 px |
| 6 | Home matrix too small for its card; muddy amber and glaring buttons in dark | full system names; the card fits the matrix; a clearer dark amber; darker primary buttons in the dark theme |

**Minor problems fixed:** title margin on the home page; a cell carrying many vocabularies shows two and "+N more".

**Not done:**
- The map holds "Unidade: death" and the subject names in English; the site does not translate map values.
- The SIH and SIHSUS naming is the map's.
