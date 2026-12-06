# CLAUDE.md — pegasus-encyclopedia

A static site rendering pegasus_data's map. Read `DESIGN.md` first; it is the design.

- **One map, many renderings.** Never re-derive meaning from pegasus_data's curation YAML here. A fact the site needs
  and the map lacks is added to the map in `../pegasus_data` (`src/pegasus_data/_compendium.py`), by the rules of that
  repository's own `CLAUDE.md`.
- **Correct meaning first.** Show every column's source of meaning; show undocumented as undocumented; never invent a
  description, bias or label to fill a page.
- **Editions.** `tools/publish_edition.py` (run in the `pegasus` conda env:
  `C:/Users/Galaxy/miniconda3/envs/pegasus/python.exe`) writes `edition/`; CI builds from it. Never edit `edition/`
  by hand.
- **Verify by reading the built pages** in the browser pane (both themes, a narrow viewport), not by the exit code.
- Interface text in the reader's words: no development vocabulary.
- Push to `origin` (github.com/LeviMelo/pegasus-encyclopedia) is allowed; nothing else outward.
- Commit in batches; documentation must not outweigh the code.
