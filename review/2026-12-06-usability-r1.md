# Usability round 1 — 2026-12-06

Site: https://levimelo.github.io/pegasus-encyclopedia/ at commit 96e579d (edition 2026-12-06.3), the first deploy of
DESIGN.md §11. Two fresh testers (Sonnet, medium effort), each told only "you are a Brazilian epidemiologist who has never
seen this site", used the live site through the built-in browser in their own tabs, starting at the home page and never
typing a URL. One heuristic evaluation (Nielsen's ten) by a fresh Opus agent, medium effort.

## Tasks

| Task (§11.6) | Tester A | Tester B |
|---|---|---|
| 1 What the site is (home only) | yes, 0 clicks | yes, 0 |
| 2 Datasets recording maternal deaths, years | yes, ~4 (search noisy; found via Topics › Deaths) | yes, 1 (home example) |
| 3 One record of SIH.RD, pitfalls | yes, 1 | yes, 2 |
| 4 I21.0 and its columns | yes, ~3 (column list long) | yes, 3 |
| 5 Admissions ↔ death certificates, reliability | yes, 3 | yes, 3 |
| 6 Dengue in 2020 | **partial**, ~4 (Enter jumped to the DENGUE column) | yes, ~6 with dead ends |
| 7 Source of a column's meaning, trust | yes, ~1 | yes, 2 |
| 8 Back to start | yes, 1 | yes, 1 |

Neither tester got lost for good. Task 6 failed the bar: header search + Enter opened the column DENGUE, column hits
outranked the dataset, and nothing said that deaths and admissions record dengue by ICD-10 code.

## Heuristic evaluation

No severity 4. Severity 3: verdicts judged on earlier data shown as plain green on routes, dataset connections and the
tour; the tour's admissions-linkage header said "Viable" over a table of I21 runs judged caution or not viable; quick
search hid SINAN.DENG; Enter opened the first suggestion; Portuguese pages put English map prose inside Portuguese
sentences. Severity 2 included: mobile navigation cut off; raw JSON and code-table years that contradict the dataset page;
matrix buttons without accessible names; "This page shows…" openings on every page.

## Changed for round 2

- Search: a dataset, system or topic is found by its name, and that name outranks a column of the same name; Enter opens a
  suggestion only when highlighted or exact (a code, a name), else the results for the words.
- Datasets finder: a typed disease or cause also points to its ICD-10 codes ("Find the codes for …"), since death,
  admission and outpatient datasets record it by code whatever their names.
- Verdicts judged on earlier data are dashed and marked "(earlier data)" everywhere; a linkage shows its largest run
  beside its best; the "on today's data" column appears only when it tells something; "linked share" is in the glossary.
- Tour: SIH.RD listed first; the admissions linkage is headed by the tally of its I21 runs, not by its best run.
- Code lookup: the columns carrying a code are grouped by system, with a filter; the curated role years (which can
  differ from the files) are no longer shown there.
- Portuguese: "Uma linha é:" introduces the English text as a marked value, not a mixed sentence.
- Mobile navigation wraps; matrix cells have accessible names; a study's parameters read as lists, not JSON.
- Page openings state the content ("Every record linkage…"), not "This page shows…"; the "This grid shows" line stays
  on charts as §11 asks.

## Reported to the parent session (map facts, not patched here)

- `vocabulary_members.first_year/last_year` (curated role years) contradict field validity: SIH.RD CID_MORTE 2006–2014
  vs 2007–2026 in the files; DIAGSEC1–8 2014–2026 vs 2015–2026.
- The map's prose (one row, pitfalls, units, verdict reasons) exists only in English; verdict reasons use internal words
  ("no kept pass or no placebo threshold").
- SIH.BASE_AIH1's description is software vocabulary ("one DuckDB database… star schema").
- Column documents name the system SIHSUS where the rest of the map says SIH.
