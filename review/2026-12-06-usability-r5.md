# Usability round 5 — 2026-12-06

Site at round 4's fixes (roles in the code export, linkage summary). Two fresh Sonnet testers (medium effort), same brief
and protocol, each told to close their tab when done.

| Task (§11.6) | Tester I | Tester J |
|---|---|---|
| 1 What the site is | yes | yes |
| 2 Maternal deaths | yes | yes |
| 3 SIH.RD | yes | yes |
| 4 I21.0 | yes | yes |
| 5 Admissions ↔ deaths | yes | yes |
| 6 Dengue in 2020 | yes | **partial**: found SINAN.DENG and the datasets recording dengue as ICD-10, but "the list does not separate the dedicated dengue dataset from datasets where it is only a code" |
| 7 Source of meaning | yes | yes |
| 8 Back to start | yes | not verified (closed the tab before the task) |

First round with a tester completing all eight tasks. Task 6 now reaches the right answer for both; the remaining
complaint is presentation.

## Changed for round 6

- The finder splits its table under two headings when a code adds datasets: "Datasets about “dengue” (n)", then "Datasets
  that record it as an ICD-10 code, among other diagnoses or causes (n)", the second sorted by how many ICD-10 columns
  each has.
- Dataset page: "Rows held" is "Rows downloaded so far", with a tip saying it is what the library fetched, not the
  dataset's size.
- Search box options carry role="option" and a spoken label.

## Heuristic evaluation (Nielsen's ten), final pass

A fresh Opus agent (medium effort) reviewed the deployed site at round 5. The structure held: no layout problem rated 3
or worse. One problem was rated 4 and six were rated 3:

| Sev. | Problem | Done |
|---|---|---|
| 4 | Population datasets connect to nothing, so deaths ÷ population looks impossible | Map gap (IBGE.POP is only in the IBGE system's own municipality list, not the canonical one): reported to pegasus_data. The route page now says why nothing connects and what to check |
| 3 | The route reports "best verdict: viable" for a linkage most of whose runs were "use with caution" | Routes give each linkage's verdict counts and list every direct way |
| 3 | English searches find no ICD-10 code | Map gap (ICD-10 labels are Portuguese only): reported |
| 3 | The join matrix implies a CNES join links patients | The worked reading and route hops say joined records share what the code identifies, a facility, not a patient |
| 3 | Stale verdicts | Glossary "earlier data" linked from the linkage list; rerunning the linkages is pegasus_data's |
| 3 | 857-option vocabulary list | A box narrows it by name or system |
| 3 | Portuguese pages keep the map's English prose | Map gap, already reported |

Also changed: entity pages open with their facts, not a description of the page; glossary entries added for hop,
competence, SIGTAP, earlier data and rows downloaded so far; the citation names the edition tag.
