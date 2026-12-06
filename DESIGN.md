# Pegasus Encyclopedia — design

Written 2026-12-06 by the session that conceived it, with full creative and architectural control given by the
author (Levi de Melo Amorim). This is the founding design; change it when the site teaches us otherwise, and say so
here.

**Revision 2 (2026-12-06, after the UI review in `review/2026-12-06/CRITIQUE.md`).** The first build was an editorial
site with decorative graphs. The author judged it a generic blog with a graph showing nothing of value, and an
independent review agreed. §1's last paragraph, §3, §4, §5 and §8 are rewritten, and §9 and §10 are new. The governing
rule now is: **an instrument, not a magazine.** Every visual answers a question a reader can act on; density,
filtering and comparison beat atmosphere.

**Revision 3 (2026-12-07, after the author's verdict on revision 2).** The author: "incredibly confusing, there's
no introduction whatsoever, poor UI organization. I myself can't comprehend how to navigate it."

**What went wrong.** Revision 2 was built around the *data model* (entities, identifiers, joins, vocabularies), not
around a visitor's mental model. Its reviews compared screenshots with expert tools (IPUMS, Athena), so they rewarded
density and never asked whether a person arriving for the first time can tell what the site is and where to go.
Specifically:
- the home page has no introduction;
- the four doors ("Find data", "Look up", "Connect", "Reference") open pages whose own titles do not match them;
- the home page's subject menu lists 59 internal entity names ("habilitation", "tanker", "beneficiaries");
- the route form offers 198 raw dataset codes;
- terms such as record-level, grain, as-of, verdict and held-out are used before they are explained.

**§11 governs over every earlier section where they conflict.** Density stays inside the working pages; orientation
comes first everywhere.

## 1. The idea

Brazilian public health data is published as silos: an information system, a folder, a file per state and year. A
researcher does not think in silos. They think: *I study deaths of pregnant women*, *I study this hospital*, *I study
dengue in this municipality*, *I need to know whether a cancer patient's radiotherapy and death can be linked*.

So the encyclopedia is **an atlas of what the data observes and how it connects**, not a catalogue of tables:

- **Organised by what the data is about** — people, births, deaths, admissions, facilities, companies, places,
  diseases, occupations, procedures, money — as well as by the system that publishes it.
- **Connections are first-class.** A shared identifier, a shared vocabulary, a crosswalk, a record linkage and a
  spatial relation are five different things, and each one decides what a study can do. Every one gets a page that
  says its grain, its time validity and how good it is.
- **Every claim shows its evidence.** A column's meaning carries the rung it came from (official layout document,
  `.DEF` file, curated by hand, publisher's web dictionary, inferred, undocumented). An undocumented column is shown
  as undocumented. A wrong meaning is worse than none.
- **Time is a dimension of everything.** Coverage by year and state, columns that appear and vanish across layout
  generations, code labels valid only inside their window, joins that answer "then" or "now".
- **Gaps are shown, not hidden.** Missing years, files that would not open, open questions, weak linkages.
- **Each build is a dated, citable edition**, pinned to the pegasus_data commit that produced its map, with a page
  saying what changed since the previous edition.

The model to beat is the working reference tool: IPUMS's variable × sample availability matrix, faceted catalogues
(ICPSR, the UK Data Service), concept lookup (OHDSI Athena), and schema-and-lineage documentation (dbt docs, DataHub).
The encyclopedia has what none of them has (provenance per meaning, judged linkages, the record-level versus
aggregate distinction) and must present it with their density. *(Revision 2 removed the night-sky home page: a force
layout whose positions encoded nothing.)*

## 2. Readers and the questions the site must answer

| Reader | Question | Where it is answered |
|---|---|---|
| Epidemiologist planning a study | Which datasets observe my subject, for which years and states? | subject (entity) pages, dataset coverage |
| Same, writing the protocol | What is one row? What are the biases and pitfalls? Did the columns change in my period? | dataset entries |
| Analyst holding a column name | What does `DIAG_PRINC` mean, where else does it occur, from which source? | variable pages |
| Anyone with a code | What is CID I21.0, SIGTAP 0303010037, CBO 225125 — valid when, carried by which columns? | code lookup |
| Linkage researcher | Can SIH admissions be linked to SIM deaths? Through which keys, how well? | link pages, routes |
| Someone joining two tables | How do I get from dataset A to dataset B — at record level, or only as aggregates? | routes |
| Reviewer / reader of a paper | What exactly is this source, and is the description trustworthy? | provenance badges, editions, citation |

## 3. Information architecture

**Four doors, not eleven tabs** (revision 2). The header is one row: name · omnibox · **Find data** · **Look up** ·
**Connect** · **Reference** · PT · theme. About and Editions go in the footer.

| Door | Task | Pages |
|---|---|---|
| Find data | Which datasets observe X, for which years, states and grain? | faceted dataset finder (the default view), subjects, systems |
| Look up | What does this code, column or dataset mean? | omnibox results, codes, variables |
| Connect | Can I join A to B, and how well? | join matrix, connection matrix, routes, linkages |
| Reference | Background | vocabularies, context, guide |

**Home is a launchpad:**
- a large omnibox that recognises a code (I21.0, 0303010037), a column name in any case, a dataset code, a subject
  or a disease word, and says what kind of thing each hit is;
- three task cards with live mini-forms (subject → datasets; code/column → meaning; A + B → route);
- the system-level connection matrix (§3.1);
- the provenance bar.

### 3.1 The connection views (replace the sky and the ego-stars)

- **Join matrix: identifiers × datasets.** This is the central technical view.
  - Rows are the record-level keys (AIH, CNES, CNS, CPF, CNPJ, APAC, DN/DO numbers…) and the place keys
    (municipality of residence and of occurrence).
  - Columns are datasets, grouped by system and collapsible to systems.
  - A cell shows the column name, its grain (one or many rows per key) and an as-of mark. Its colour is the kind:
    record key, place, personal identifier (flagged).
  - Reading across a row answers "what can I join to a hospital?"; reading down a column answers "what can this
    dataset be joined by?".
- **Connection matrix: systems × systems**, expandable to datasets.
  - Each cell takes the colour of its strongest connection: shared record key (solid teal), judged linkage (teal
    shaded by its best verdict), aggregate only (amber), none (empty).
  - Clicking a cell opens the route for that pair.
- **Availability grid**, IPUMS-style: subjects or column names × datasets, or × years inside one dataset. Each cell
  shows presence and evidence rung. This is the study-design view on subject and variable pages.
- **Linkage viability:** a state × year heatmap of run verdicts per linkage, each cell drilling into its run. The
  scatter is secondary, with the y-axis fitted to the data.

```text
/systems/<SYS>/           what the system is, its authority, its datasets on a timeline
/datasets/<CODE>/         the entry (see §4)
/variables/<NAME>/        one column name across every dataset that carries it, its meanings, valid years
/subjects/<ENTITY>/       e.g. facility, person, municipality: every dataset/column observing it, grain,
                          as-of caveats, crosswalks, the links that join through it
/vocabularies/<SYSTEM>/   ICD-10, CBO, SIGTAP, IBGE municipality codes...: who uses it, versions, bridges,
                          a browsable code tree
/codes/                   lookup: any code → label by validity window, hierarchy, the columns that carry it
/links/<NAME>/            a record linkage: the two sides, same event or same person, passes and keys,
                          verdict, chance rate vs held-out agreement (chart with the viable/caution bands)
/routes/                  connect A and B: a path through the graph, each hop with key, grain and caveat;
                          record-level routes are kept apart from aggregate-only routes
/context/                 municipal context fields, populations, the IBGE SIDRA tables index
/guide/                   short explainers: the five kinds of connection, reading provenance, grain, as-of joins,
                          deterministic vs probabilistic linkage
/editions/                each edition, its pegasus_data commit and map date, and what changed
/about/                   how to cite, method, licence, the pegasus_data project
```

**The route distinction is the site's sharpest idea.** A route through a shared identifier (CNES, AIH) or a judged
linkage joins *records*; a route through a shared vocabulary or place (CBO, municipality) only lets you compare
*aggregates*. Mixing the two is a classic error (an ecological inference passed off as an individual one). The route
finder colours and labels every hop by which of the two it allows, and a whole route is record-level only if every
hop is.

## 4. The dataset entry (revision 2 order)

A left rail lists the system's datasets, with the current one highlighted and the "start here" dataset marked. The
main column uses the full width.

1. **Compact header:** code, English and Portuguese names, system, years, states, grain and unit; "one row is" as the
   lead sentence; the keys it carries, as chips linked to the join matrix.
2. **Biases and pitfalls**, each with its source. This is what a protocol needs first.
3. **Columns table**, the data dictionary.
   - It is full height, with no inner scroll box, and its header stays fixed.
   - Columns: name (mono), meaning, source-of-meaning badge, vocabulary (linked), subject (linked),
     personal-identifier flag, and years present as a mini timeline, never clipped text.
   - A text filter, plus filters by source and by vocabulary. Export to CSV.
4. **Coverage.** When complete it is one line ("all 27 states, 1992–2026, no gaps"); the year × state grid opens only
   when there are gaps, or on demand. Layout generations are a labelled strip.
5. **Column lifetimes** with readable labels; clicking a bar scrolls to the column's row.
6. **Connections as a list grouped by kind** (record keys with grain, judged linkages with verdict, shared
   vocabularies, places). No ego-graph.
7. **How to read it** (the `pegasus_data` call and CLI command); **open questions**; a copyable citation.

## 5. Visual identity

- **An instrument register (revision 2).**
  - One sans for everything (IBM Plex Sans), with a mono (IBM Plex Mono) for codes, column names and numbers in
    tables. Serif is dropped.
  - A 13–14 px base in tables, with tight rows (about 32 px) and tabular numerals.
  - Headings are modest (page title about 24 px). Ledes are one line, or removed.
  - Full-width layouts with left rails on entity pages, and no narrow prose measure except in the guide.
  - Colour carries meaning only: the evidence ramp, the record-level versus aggregate hues, verdicts. Neutral
    elsewhere.
  - Dark mode keeps fills desaturated.
- **Working-tool affordances everywhere:** sortable tables with fixed headers, facets, counts on every filter,
  copyable identifiers and citations, CSV/JSON export of every table, and URLs that encode the filter state.
- **Forgiving URLs.** `/columns/<NAME>` and `/variables/<NAME>` resolve in any case. Every entity has a short,
  guessable path.
- **Evidence ladder colours:** one sequential ramp from strongest (official layout) to weakest (inferred); undocumented
  is hatched grey, never a colour that reads as "fine". The same badge everywhere.
- **Connection colours:** record-level (identifier, linkage) vs aggregate-level (vocabulary, place) are two fixed
  hues used consistently in graphs, routes and lists.
- Interface text is in the reader's words: no development vocabulary (no "role", "curation", "compendium" in
  labels; "subject", "source of this meaning", "map").
- Two interfaces: English at the root, Portuguese under `/pt/`, every page in both, with a switch that keeps the page
  and `hreflang` links. Portuguese pages put the official name first. The map's prose stays in the language the map
  holds it in (English), marked `EN` on Portuguese pages; a meaning is never machine-translated. Search matches
  Portuguese, accents or not, and is indexed per language.

## 6. Architecture

```text
pegasus_data (repo)                       pegasus-encyclopedia (this repo)
  _compendium.py → the map (SQLite) ──┐
  resources/*.parquet (code labels) ──┤   tools/publish_edition.py  (author's machine, pegasus env)
                                      └─►   writes edition/edition.json, commits, tags edition-YYYY-MM-DD,
                                            releases it with the map attached (map.sqlite.gz)
                                           GitHub Actions on push and on release:
                                             tools/build_data.py   latest release's map → JSON shards (stdlib)
                                             astro build           static pages
                                             pagefind              search index
                                             deploy to GitHub Pages
```

- **One map, many renderings.** pegasus_data's compendium is the single description of what pegasus_data holds (its
  ADR-0216). The CLI's `info`, the manual and this site are renderings of it. Nothing here re-derives meaning from
  curation YAML: if the site needs a fact the map lacks, the fact is added to the map in pegasus_data, so `info`,
  `search` and PegaSUS see it too.
- **Editions are GitHub Releases** (decided 2026-12-06): the map is the release's asset, not a file in git, because a
  30 MB map per edition would bloat the history and a release is citable (a Zenodo DOI later).
- **The link between the repos is the edition.** `edition/edition.json` names the pegasus_data commit, the map's build
  time and its schema version. Code labels are read from pegasus_data's committed `resources/` at that same commit.
  An edition is reproducible from those two facts. The code lookup's rows are exported at publication through
  pegasus_data's own readers (`tools/export_codes.py`: the canonical tables, each system's label-pack rows with their
  windows, the code trees) and attached to the release as `codes.sqlite.gz`, so the site never re-reads the resources
  by rules of its own.
- **Static, no server.** Astro (content from JSON, interactive islands only where needed); no graph
  library (connections are matrices and tables, revision 2); charts drawn as SVG at build time (coverage, column lifetimes, timelines: static, themable, readable without
  JavaScript; Observable Plot where a chart needs client-side interaction); search with
  Pagefind; code lookup from JSON shards loaded on demand: per vocabulary, by the code's first two characters and
  by label word (DuckDB-WASM only if shards prove too coarse).
- **Graceful contract.** The build reads the map's tables by name and degrades a page (with a visible note) when a
  table is absent, so the site never breaks when pegasus_data's map evolves.
- **Privacy.** Only metadata is published. Personal identifiers (CPF, CNS, names) appear as flagged connections,
  never with values; no observed-value frequencies are published for identifying columns or small cells.

## 7. The connections layer (built in pegasus_data)

The map today renders only three hand-curated join keys and a thin list of links, although pegasus_data holds far
more: 12,053 typed column roles (subject and property per column), 21 link specifications with stored, judged runs,
the CNES–CNPJ crosswalk, code bridges, the geography hierarchy, the ontology's aliases and editions. The connections
layer adds these to the map as tables (names settled in pegasus_data and documented there):

- **subjects and their members** — every dataset/column observing an entity, with property, kind, grain, as-of and
  years;
- **vocabularies and their members** — canonical code systems per column (not raw `.CNV` file lists), versions,
  bridges;
- **link details** — passes and keys, runs, verdict, chance rate, held-out agreement, same event or same person;
- **crosswalks, code bridges, geography levels, dataset aliases and editions, open questions.**

## 8. Phases

1. Skeleton, design system, systems and dataset entries, variables, search, editions, deploy. *(from the current map)*
2. Subjects, vocabularies, links, routes, the sky. *(from the connections layer)*
3. Code lookup and code trees; context and SIDRA index; guide pages.
4. Portuguese interface; edition diffs; publication that is a no-op unless the map's content changed (a content digest
   in `edition.json`), so it can run on a schedule.
5. **Revision 2 (instrument redesign).** The four doors and the one-row header; the launchpad home with the omnibox;
   the faceted dataset finder; the join matrix and the connection matrix (the sky and ego-stars removed); dataset
   entries in the new order; subject pages as availability grids; linkage viability heatmaps; code lookup by text
   and prefix with ranking; Context regrouped by reader concept; the §10 fixes.

## 9. Judging the UI

"Deployed and the counts match" is not done. Every UI change ends with:
- full-page screenshots of every major page in both themes at 1440 px and at 390 px (Playwright, into
  `review/<date>/`, gitignored);
- a reading of each screenshot against one question: what can a reader do or decide here that they could not without
  this page?
- a visual that answers no such question is removed.

## 10. Defects found by the 2026-12-06 review

**In the map (fixed in pegasus_data, never patched in the site):**
- Link descriptions in API vocabulary ("params.codes", "the caller's codes").
- Linkage runs that are test runs (codes `ZZZ`), and run periods recorded as concatenated strings.
- SIH.RD CBOR assigned to CBO 2002 while its meaning says the CBO-1994 vintage.
- A gotcha stored as a serialised dict (SIH.RD `VAL_TOT`).
- The "1 datasets" style counts are the site's, not the map's.

**In the site:**
- The provenance template ("comes from curated by hand…"), "1 datasets", the edition label (2026-12-06 versus .2,
  and a diff "with itself").
- Snake_case linkage titles (give human titles, keep the identifier in mono).
- Internal file paths and ADR numbers in reader text.
- Unrelated "joins that do not exist" on a route.
- "Confidence in this entry" unexplained; SIH.CM showing "0 columns" unexplained.

## 11. Orientation first (revision 3)

### 11.1 The test every page must pass

A health researcher who has never seen the site lands on any page from a search engine. Within 30 seconds they must
be able to say:
- what the site is;
- what this page shows;
- what they can do here;
- where to go next.

Any term they cannot understand without the guide is a defect.

### 11.2 Home page, top to bottom

1. **Introduction.**
   - Site name, then three or four plain sentences: a guide to Brazil's public health datasets (deaths, births,
     hospital admissions, notifiable diseases, outpatient care, health facilities, population and context data)
     published by the Ministry of Health (DATASUS), IBGE and others.
   - For each dataset it explains what one record is, which years and states exist, what every column and code
     means and where that meaning comes from, and how datasets can be combined.
   - Who it is for: researchers planning studies with this data.
   - One line on the relation to the pegasus_data library.
2. **Search**, labelled with what it finds.
3. **"What do you want to do?"** Five plain entry points, each with one real example:
   - *Find datasets on a topic* — "maternal deaths", "dengue cases";
   - *Understand one dataset* — "SIM death certificates";
   - *Look up a code or a column* — "I21.0, acute myocardial infarction", "DIAG_PRINC";
   - *Combine two datasets* — "hospital admissions with death certificates";
   - *Learn how this data works* — the guide.
4. **What is covered.** The main information systems as a short list, each with a one-line plain description and a
   link: SIM deaths, SINASC live births, SIH hospital admissions, SIA outpatient care, SINAN notifiable diseases,
   CNES health facilities, IBGE population, and the rest under "all systems".
5. **"New here? Follow one question from start to finish"**, linking to the tour (§11.5).
6. Edition and provenance as one quiet line. The connection matrix leaves the home page for the combining section.

### 11.3 Navigation

- **Top navigation uses plain nouns that name the destination:** Datasets · Topics · Codes and columns · Combining
  datasets · Guide · About. Each label opens a page whose title is that same label.
- **Every section landing page** opens with a heading, a two- or three-sentence introduction (what is here, how to
  use it), and the ways in (lists, filters).
- **Breadcrumbs** on every page below a landing page.
- **The home page's "topics"** are what researchers study: deaths, births, hospital admissions, outpatient care,
  notifiable diseases (by disease), facilities, professionals, medicines, vaccination, population, places, money.
  - Group the map's subjects under them in a declared mapping kept in the site's own presentation layer: this is
    presentation, not meaning.
  - Internal entity names appear only inside a topic, with their description.
- **Dataset choosers** show readable names grouped by system ("SIM — death certificates (SIM.DO)"), with
  type-to-filter. No list of raw codes.

### 11.4 Every page explains itself

- **A one-sentence "This page shows…"** under each title.
- **Every chart, matrix and grid has a "How to read this" line** with one worked reading. For example: "The CNES row,
  SIH.RD column: SIH.RD's CNES column names the hospital, so admissions can be joined to facility records."
- **Jargon** (record-level join, aggregate comparison, rows per value, as-of, verdict, chance rate, held-out check,
  source of meaning, edition):
  - each term is plain words first, with the technical term after it;
  - its first use on a page has a hover or tap definition from one glossary;
  - the glossary is a guide page.
- **Empty and error states** say what happened and what to try.

### 11.5 The tour

`/tour/` follows one real question end to end, with links into the real pages at each step: in-hospital deaths
after acute myocardial infarction, SUS admissions, 2015–2020.
1. Which datasets observe admissions and deaths.
2. What one row of SIH.RD is, and its pitfalls.
3. The diagnosis column and the I21 codes.
4. Coverage for those years.
5. Whether admissions can be linked to death certificates, and how good that linkage is.
6. What cannot be done.

The tour uses only what the map says.

### 11.6 How revision 3 is judged

Usability testing, not screenshot critique.

- **Naive testers.** Fresh agents, each told only "you are a Brazilian epidemiologist who has never seen this site",
  use the deployed site in a real browser, starting from the home page. They think aloud on every page: what they
  expect, what they see, where they are confused. They may not type URLs.
- **Tasks:**
  1. Say what the site is, after the home page only.
  2. Find which datasets record maternal deaths, and for which years.
  3. Find out what one record of SIH.RD is and its main pitfalls.
  4. Find what code I21.0 means and which columns carry it.
  5. Find whether hospital admissions can be linked to death certificates, and how reliable that is.
  6. Find which datasets cover dengue in 2020.
  7. Find where a column's meaning comes from and how much to trust it.
  8. Get back to the start from a deep page.
- **Each tester reports** per task: success or failure, the clicks taken, every point of confusion, and every term not
  understood.
- **A separate heuristic evaluation** checks Nielsen's ten heuristics page by page.
- **Done** when two independent testers complete every task from the home page without getting lost, and the
  heuristic evaluation finds no severe problem. Each round's report goes in `review/<date>-usability-r<n>.md`.
