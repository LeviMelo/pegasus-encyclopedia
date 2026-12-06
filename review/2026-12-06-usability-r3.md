# Usability round 3 — 2026-12-06

Site at commit of round 2's fixes (edition 2026-12-06.3). Two fresh Sonnet testers (medium effort), same brief and
protocol: own tab, start at the home page, no typed URLs.

| Task (§11.6) | Tester E | Tester F |
|---|---|---|
| 1 What the site is | yes, 0 | yes, 0 |
| 2 Maternal deaths | yes, 2 (home example) | yes, 1 (home example) |
| 3 SIH.RD | yes, 3 | yes, 2 |
| 4 I21.0 | yes, 3 | yes, 3 |
| 5 Admissions ↔ deaths | yes, 3 | yes, ~5 (one mis-click) |
| 6 Dengue in 2020 | **partial**, ~6 (Topics, full text, finder, codes) | **partial**, ~4 (Enter → SINAN.DENG; finder showed the generic note) |
| 7 Source of meaning | yes, 3 | yes, 3 |
| 8 Back to start | yes, 1 | yes, 1 |

Task 6 failed a third time, for a reason found by checking the live page: the ICD-10 inclusion of round 2 works, but it
waited for the 840 KB search index, and testers read the page before it arrived, so they saw the generic note and only
SINAN.DENG. The year was never part of the answer either. Other friction: every verdict "(earlier data)" left testers
unsure whether linkages hold; the 857-option vocabulary list; SIH.RD "listed under" Births and Outpatient care.

## Changed for round 4

- ICD-10 category labels are carried in the finder page (built from the code lookup's ICD-10 tree, one function shared
  with the search index), so a disease is recognised at first paint.
- A year typed among the words ("dengue 2020") is a year: the finder narrows to it, and the search box offers
  "Datasets that record “dengue” in 2020", which Enter opens.
- The search box always offers "Datasets that record “…”" for plain words; the search page opens with "Best matches"
  from the same ranking as the search box (moved to src/lib/omnirank.ts, one ranking for both).
- Find a code: vocabularies grouped (standard classifications, then each system's own tables).
- Dataset page: "Topic" (its system's) apart from "Also has columns about" (topics reached through its columns).
