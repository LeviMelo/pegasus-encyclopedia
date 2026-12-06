# Review round 1: 2026-12-06, redesign commit 50ef461

Screenshots: `tools/screenshots.py` against a local preview, at 1440 px in both themes and at 390 px. Critic: a fresh
Opus agent at medium effort, given only the screenshots and the readers' questions in DESIGN §2.

**Verdict:** major problems remain. Lookup, routes and linkage come close to the reference tools; dataset and column
documentation do not.

| # | Major problem | Action |
|---|---|---|
| 1 | Dataset columns table is wider than its box: meanings wrap a word per line, years are off-screen | fixed widths (`table-layout: fixed`), first sentence in the row, the rest under "More" |
| 2 | Pitfalls hold serialised mappings and "(§19)" references | map-side (four datasets' gotchas, three datasets' § references): reported to the map session, not patched in the site |
| 3 | 390 px pages scroll sideways; the dataset rail sits above the content | grid track `minmax(0, 1fr)`, wrapping, tables scroll in their own box; rail hidden on narrow screens |
| 4 | Portuguese: mixed languages, English enum values, plural errors, "Sujeito" | "Entidade"; confidence and status translated; plurals through one helper; the EN mark once per list. The map's prose and subject names stay English, marked (the site never machine-translates) |
| 5 | Matrices mostly empty; counts lost in the hatching; grey not in the legend; labels cut off | systems linked only through aggregates folded behind a button; counts on a solid chip; legend completed; full names; join matrix opens on the systems with the most record keys |
| 6 | Linkage header says "Viable" while no run is current | the verdict is labelled historical and muted when no run is current. The period string waits for the map's structured run columns |
| 7 | Code lookup: a same-characters hit in SISCAN reads as a match; ICD-10 without its dot | a divider row says where the shared classifications end and other code tables begin; ICD-10 codes shown as I21.0 |

**Minor problems:** column title size, footer commit label and finder options with no datasets are fixed. Monospace is
now kept off system names in the matrices and the finder.

**Not done:**
- The 2070 end of the year range is correct: IBGE projects population to 2070.
- The ICD-10 English titles are absent from the map.
