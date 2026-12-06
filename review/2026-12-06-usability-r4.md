# Usability round 4 — 2026-12-06

Site at round 3's fixes (edition 2026-12-06.3). Two fresh Sonnet testers (medium effort), same brief and protocol. The
first tester H could not open a tab (the browser's tab limit, held by earlier testers' tabs); the tabs were closed and a
fresh tester (H2) ran instead. H2 had the pane hidden and read pages as text, without screenshots.

| Task (§11.6) | Tester G | Tester H2 |
|---|---|---|
| 1 What the site is | yes, 0 | yes, 0 |
| 2 Maternal deaths | yes, 1 (home example) | yes, 1 (home example) |
| 3 SIH.RD | yes, 2 | yes, 2 |
| 4 I21.0 | yes, 3 | yes, 3 |
| 5 Admissions ↔ deaths | yes, 5 | yes, 4 |
| 6 Dengue in 2020 | **partial**, 3: found SINAN.DENG and the ICD-10 datasets, but 94 rows overwhelmed | **partial**, 3: "APAC bariatric surgery" listed for dengue; nothing separates a dengue dataset from one with an ICD-10 column |
| 7 Source of meaning | yes, 3 | yes, 2 |
| 8 Back to start | yes, 1 | yes, 1 (breadcrumb) |

Both testers reached the answer to task 6 in three clicks through "Datasets that record dengue", the step round 3 added,
but judged the list noise. The map's roles show why: 58 of the 95 datasets with an ICD-10 column are notifiable-disease
files whose ICD-10 column is the file's own disease (`case.disease`), which cannot hold another one.

## Changed for round 5

- The code export carries each column's role (tools/codes.py). The finder leaves out columns whose role is the file's
  own disease, and its summary groups the datasets found by code by what the column is about (death, admission,
  authorisation…), with the year asked: "Covering 2020, in ICD-10 columns about death (…): SIM.DO…".
- A linkage's summary states the most common verdict ("Most runs were judged Use with caution (146 of 189)") and that
  the answer depends on state, years and codes.
