# Review round 4: 2026-12-06, commit 70b49b4

Same method, with a fresh Opus critic. **Verdict:** one major problem remains. At desktop width the critic judged the
site level with IPUMS, ICPSR, Athena and dbt docs: the dataset page better than ICPSR's, the code lookup close to
Athena.

| # | Major problem | Action |
|---|---|---|
| 1 | Find datasets at 390 px: words break letter by letter; the facets push the first result 1,100 px down | below 600 px each dataset is a labelled stack; below 900 px the facets are a "Filters" drawer. The first result now starts at 417 px |

**Minor problems fixed:**
- the home subject picker opens on "Choose a subject", not on the first subject;
- the subject grid's legend explains its numbers, and they are legible on dark cells.

**Found while checking:**
- Labelling a one-state dataset "national" (round 3) was a guess. The map counts the distinct state codes in the file names, and ANS datasets described as "by state" have one such code.
- The column is therefore "States in file names", with the count and no reading of it.

**Left:**
- the code lookup's carriers are one click away;
- the summary line above the runs table;
- the size of the "·t" glyph in the join matrix;
- the systems matrix leaves part of the page empty.
These are polish. The content items (pitfall strings, run periods, subjects missing datasets) are the map's.
