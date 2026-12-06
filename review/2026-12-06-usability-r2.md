# Usability round 2 — 2026-12-06

Site at commit 615bd1a (round 1 fixes), edition 2026-12-06.3. Two fresh Sonnet testers (medium effort), same brief and
protocol as round 1: own browser tab, start at the home page, no typed URLs. No heuristic evaluation this round (round 1's
severity-3 problems were addressed; the next one runs with the final round).

| Task (§11.6) | Tester C | Tester D |
|---|---|---|
| 1 What the site is | yes, 0 | yes, 0 |
| 2 Maternal deaths | yes, 3 (search, Enter, result) | yes, 1 (home example) |
| 3 SIH.RD | yes, 2 | yes, 2 |
| 4 I21.0 | yes, 3 | yes, 3 (used the new filter in the column list) |
| 5 Admissions ↔ deaths | yes, 3 (wanted an I21 answer; it is in the tour) | yes, 3 (read the best verdict as the linkage's) |
| 6 Dengue in 2020 | **partial**, 3: Enter opened SINAN.DENG; no list with deaths and admissions | **partial**, 3: followed "Find the codes", inferred SIM/SIH from the columns |
| 7 Source of meaning | yes, 1 | yes, 3 |
| 8 Back to start | yes, 1 | yes, 1 |

Round 1's search and Enter fixes worked (dengue → SINAN.DENG; maternal deaths → SIM.DOMAT). Task 6 still failed the bar:
the site named the ICD-10 route but never produced the list.

## Changed for round 3

- Datasets finder: when the words match ICD-10 categories (dengue → A90, A91, A97), the note names the codes and the
  datasets that write ICD-10 codes are included in the list by default, marked ICD-10, after the datasets named for the
  words, most ICD-10 columns first; the year filter applies to them. A checkbox takes them out.
- Linkage page: "Verdicts" shows the tally of all runs, marked when judged on earlier data, instead of a "best verdict";
  the largest run stays beside it. The linkages list says "Best run's verdict".
