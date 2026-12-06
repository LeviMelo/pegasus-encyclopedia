# Pegasus Encyclopedia — design

Written 2026-12-06 by the session that conceived it, with full creative and architectural control given by the
author (Levi de Melo Amorim). This is the founding design; change it when the site teaches us otherwise, and say so
here.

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

The name: Pegasus (PEGAr dados do SUS) is also a constellation. The home page is a night sky — systems as
constellations, datasets as stars, the entities they observe as the bright hubs that tie the sky together — and
that is not decoration: it is the real connection graph, and clicking any star opens its entry.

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

```text
/                         the sky (connection graph) + search + four doors:
                          systems · subjects · find a code · connect two datasets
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

## 4. The dataset entry

1. **Header:** official Portuguese name, English name, system, years, states, status, confidence; the one-sentence
   "one row is".
2. **Coverage strip:** heatmap of year × state (file present / missing / failed to open), with schema generations
   marked along the year axis.
3. **Column lifetimes:** each column as a bar across the years it exists (a Gantt of the layout), so a change in the
   reader's period is visible at a glance.
4. **Columns table:** name, meaning, provenance badge, code system (linked to its vocabulary page), subject role
   (linked to its subject page), personal-identifier flag. Filterable.
5. **Connections:** a small ego-graph plus the list: keys shared (with grain), vocabularies used, links judged,
   crosswalks reachable.
6. **Biases and pitfalls**, each with its source.
7. **How to read it:** the `pegasus_data` call and CLI command that load it.
8. **Open questions and decisions** that concern it, linked to pegasus_data's own documents.

## 5. Visual identity

- **Two registers.** The home sky is dark (deep navy, stars in muted warm white, entity hubs in one accent). Content
  pages are light, editorial and quiet: they are for reading and citing. Both have a dark mode.
- **Type:** a serif for headings and prose (e.g. Source Serif 4), a humanist sans for UI and tables (e.g. IBM Plex
  Sans), a mono for codes and column names (IBM Plex Mono). Codes are always mono.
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
- **Static, no server.** Astro (content from JSON, interactive islands only where needed); graphs with
  graphology + sigma.js (the sky) and a lighter renderer for ego-graphs; charts drawn as SVG at build time (coverage, column lifetimes, timelines: static, themable, readable without
  JavaScript; Observable Plot where a chart needs client-side interaction); search with
  Pagefind; code lookup from per-vocabulary JSON shards loaded on demand (DuckDB-WASM only if shards prove too
  coarse).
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
