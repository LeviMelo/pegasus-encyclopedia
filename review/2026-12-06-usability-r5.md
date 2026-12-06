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
