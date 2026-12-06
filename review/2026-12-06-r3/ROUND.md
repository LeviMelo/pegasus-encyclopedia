# Review round 3: 2026-12-06, commit 726f219

Same method, with a fresh Opus critic. **Verdict:** major problems remain. On desktop, every reader question has an
answer except which columns carry a code.

| # | Major problem | Action |
|---|---|---|
| 1 | "Carried by" repeats the vocabulary's count on every code; the heading says "1 row" while the filter says 7 | the column is "Columns using its vocabulary", listed on the vocabulary's first row and pointed to after; the heading counts the rows shown and the rows held in other tables |
| 2 | Linkage page at 390 px: passes split mid-word; 189 run cards | passes stack; on a phone a run shows method, period, place, verdict, chance and pairs, and the rest stays on wider screens |
| 3 | Dataset page: the answer to "did the columns change?" sits below 128 rows; 20 pitfalls in one box | coverage and column lifetimes now come before the columns table (a deliberate change to the DESIGN §4 order, following ICPSR and IPUMS); five pitfalls shown, the rest under "more" |
| 4 | Dark theme: amber cells outweigh the teal | aggregate-only cells are a faint amber tint with an amber edge in the dark theme |

**Minor problems:**
- Fixed:
  - the legend's "same system" now says its datasets are not joined;
  - the join matrix's helper text matches its button;
  - finder options with no datasets are hidden (a CSS rule had kept them visible);
  - a one-file dataset shows "national" under States;
  - the footer stays at the bottom on short pages.
- Map-side:
  - the period strings;
  - "baby" and "death" as subject and unit names;
  - the SIH.RD pitfalls text;
  - the facility subject lacks every CNES dataset. This was reported to the map session.
