# UI review, 2026-12-06 (editions 2026-12-06.2, phases 1–4)

The author judged the UI to be a generic blog layout, with a home graph that is crowded and shows nothing of value:
decoration rather than a technical instrument. The screenshots (gitignored, regenerable with the Playwright script
described in `DESIGN.md` §9) were reviewed by an independent colleague, an Opus agent given only the screenshots and
the readers' tasks, and by the designing session. The two reviews agree. The redesign is `DESIGN.md` revision 2.

## Verdict

The prose and the data are the product's strength: honest meanings, the evidence ladder, the record-level versus
aggregate split. The interaction model is a magazine:

- serif display headings, a narrow measure on wide screens, long ledes;
- read-only lists with almost no facets;
- decorative graphs.

The tools these readers use daily are built the other way round: IPUMS (the variable × sample availability matrix),
ICPSR and the UK Data Service (faceted catalogues), OHDSI Athena (concept lookup), NHANES and the UK Biobank Showcase
(variable pages with per-cycle availability), and dbt docs and DataHub (schema and lineage).

## Failures, by severity

1. **Credibility leaks on a site whose selling point is correct meaning.** Some come from the map and are fixed in
   pegasus_data; others are the site's own. They are listed with their owners in `DESIGN.md` §10.
2. **The graphs encode nothing.**
   - The home sky is a force layout whose positions mean nothing, with about 40 unlabelled subject hubs and the
     aggregate layer hidden.
   - The dataset ego-star is a list drawn as a circle.
   - The linkage scatter overplots on the 100% line.
3. **Information architecture.** There are eleven peer tabs mixing entities, tools and documentation; search is a
   small box on a second header row; and there is no faceted dataset finder.
4. **The dataset entry's order and density.**
   - A complete coverage grid takes half a screen to say "complete".
   - Biases come after about 5,000 px.
   - The columns table sits in an inner scroll box, the personal-identifier flag is missing, and years are clipped.
   - Lifetime labels are about 7 px tall.
5. **Subject pages are flat logs** (77 rows, with the same column repeated 40 times) where a matrix was needed.
   Context is a developer module reference.
6. **Code lookup.** It has no text or prefix search, no ranking, and repeated rows for one label across windows. The
   column list ("234 more columns") cannot be expanded.
7. **Linkage pages.** They cannot answer "is it viable for my states and years?", and the run table has a garbled
   period column.

## What the designing session got wrong

It optimised for a striking first impression (the constellation conceit, an editorial register) over the reader's
repeated tasks, and it accepted "deployed and counts match" as done without judging the pages as a user would.
Revision 2 states the inverse principle: every visual must answer a question a reader can act on, and density and
filtering beat atmosphere.
