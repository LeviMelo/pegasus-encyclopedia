"""The code lookup's files: one shard per vocabulary, an index from a code to the vocabularies that hold it, and the
hierarchies, written under public/ and fetched by the page only when a reader looks a code up.

Rows come from the edition's ``codes.sqlite`` (written by ``export_codes.py`` through pegasus_data's own readers) and,
for the small DATASUS lists, from the map's ``vocabulary_codes``. Nothing is read from anywhere else.
"""

from __future__ import annotations

import json
import re
import shutil
import sqlite3
from collections import defaultdict
from pathlib import Path

from connections import slug

PUBLIC = Path(__file__).resolve().parents[1] / "public" / "codes-data"


def key(code: str) -> str:
    """The index file a code is listed in: its first two characters, upper-cased, anything else as ``_``."""
    k = re.sub(r"[^A-Z0-9]", "_", (code or "").strip().upper()[:2])
    return k.ljust(2, "_")


def dump(rel: str, data) -> int:
    p = PUBLIC / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    s = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    p.write_text(s, encoding="utf-8")
    return len(s)


def build(m, codes_db: Path | None, write) -> dict:
    if PUBLIC.exists():
        shutil.rmtree(PUBLIC)
    if "vocabularies" not in m.tables:
        write("codes.json", {"present": False, "reason": "map"})
        return {"present": False}
    if codes_db is None:
        write("codes.json", {"present": False, "reason": "codes"})
        return {"present": False}
    vocabs = m.rows("vocabularies", "SELECT vocabulary, scope, label, system, kind, codes FROM vocabularies ORDER BY scope, vocabulary")
    # one entry per column, its years the widest any declaration gives; a name that is no dataset (a template) is
    # kept but marked, so the page does not link it
    known = {r["code"] for r in m.rows("datasets", "SELECT code FROM datasets")}
    merged: dict = defaultdict(dict)
    for r in m.rows("vocabulary_members", "SELECT vocabulary, dataset, column_name, first_year, last_year FROM vocabulary_members ORDER BY dataset, column_name"):
        e = merged[r["vocabulary"]].setdefault((r["dataset"], r["column_name"]), [r["dataset"], r["column_name"], None, None, r["dataset"] in known])
        if r["first_year"] is not None:
            e[2] = min(e[2], r["first_year"]) if e[2] is not None else r["first_year"]
        if r["last_year"] is not None:
            e[3] = max(e[3], r["last_year"]) if e[3] is not None else r["last_year"]
    members = {v: list(cols.values()) for v, cols in merged.items()}
    rows = defaultdict(list)
    for r in m.rows("vocabulary_codes", "SELECT vocabulary, code, label, valid_from, valid_to FROM vocabulary_codes ORDER BY vocabulary, code"):
        rows[r["vocabulary"]].append([r["code"], r["code"], r["label"], r["valid_from"], r["valid_to"]])
    c = sqlite3.connect(codes_db)
    for v, lo, hi, lab, vf, vt in c.execute("SELECT vocabulary, code_lo, code_hi, label, valid_from, valid_to FROM codes ORDER BY vocabulary, code_lo, valid_from"):
        rows[v].append([lo, hi, lab, vf, vt])
    unlabelled = dict(c.execute("SELECT vocabulary, reason FROM unlabelled"))
    trees = defaultdict(dict)
    for s, code, lab, level, parent, vf, vt in c.execute("SELECT structure, code, label, level, parent, valid_from, valid_to FROM trees"):
        trees[s][code] = [lab, level, parent, vf, vt]
    c.close()

    index = defaultdict(lambda: defaultdict(list))
    ranges = []
    listing, size = [], 0
    for i, v in enumerate(vocabs):
        vid = v["vocabulary"]
        rs = rows.get(vid, [])
        tree = vid if vid in trees else None
        listing.append([slug(vid), v["label"] or vid, v["scope"], v["system"], v["kind"], len(rs), tree, len(members.get(vid, []))])
        size += dump(f"v/{slug(vid)}.json", {"vocabulary": vid, "label": v["label"] or vid, "scope": v["scope"], "system": v["system"],
                                             "kind": v["kind"], "rows": rs, "columns": members.get(vid, []), "tree": tree,
                                             "unlabelled": unlabelled.get(vid)})
        seen = set()
        for lo, hi, *_ in rs:
            if lo != hi:
                ranges.append([i, lo, hi])
            elif lo not in seen:
                seen.add(lo)
                index[key(lo)][lo].append(i)
        if tree:  # a tree's chapters and groups are codes a reader may look up too
            for code in trees[tree]:
                if code not in seen:
                    seen.add(code)
                    index[key(code)][code].append(i)
    size += dump("vocabularies.json", listing)
    size += dump("ranges.json", ranges)
    for k, entries in index.items():
        size += dump(f"index/{k}.json", entries)
    for s, t in trees.items():
        size += dump(f"tree/{s}.json", t)
    summary = {"present": True, "vocabularies": len(listing), "rows": sum(len(r) for r in rows.values()),
               "codes": sum(len(e) for e in index.values()), "ranges": len(ranges), "trees": sorted(trees),
               "unlabelled": len(unlabelled), "index_files": sorted(index), "bytes": size}
    write("codes.json", summary)
    return summary
