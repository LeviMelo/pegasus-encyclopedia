"""The code lookup's files, written under public/codes-data/ and fetched by the page only for the query a reader types.

  vocabularies.json   the listing: one entry per vocabulary (slug, label, scope, system, kind, rows, tree, columns)
  v/<slug>.json       a vocabulary's meta, the columns that carry it and its first CHUNK rows
  r/<slug>/<n>.json   the following chunks of rows (one row per vocabulary, code and label; its validity windows merged)
  c/<kk>.json         code index: the rows whose code starts with the two characters kk, and the ranges that span them
  t/<kkk>.json        label index: for each word (accents and case folded) the rows whose label holds it
  tree/<s>.json       the hierarchies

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

from connections import fold, slug

PUBLIC = Path(__file__).resolve().parents[1] / "public" / "codes-data"


CHUNK = 256
CHARS = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
STOP = {"dos", "das", "nos", "nas", "com", "por", "para", "que", "sem", "uma", "uns", "ele", "ela", "mais", "the", "and", "for"}


def key(code: str) -> str:
    """The code-index file a code is listed in: its first two characters, upper-cased, anything else as ``_``."""
    k = re.sub(r"[^A-Z0-9]", "_", (code or "").strip().upper()[:2])
    return k.ljust(2, "_")


def tokens(label: str) -> set[str]:
    """The words of a label, folded to lower-case ASCII; words under three characters and stop words are not indexed."""
    return {t for t in re.findall(r"[a-z0-9]+", fold(label or "").lower()) if len(t) >= 3 and t not in STOP}


def b36(n: int) -> str:
    out = ""
    while True:
        n, r = divmod(n, 36)
        out = CHARS[r].lower() + out
        if not n:
            return out


def dump(rel: str, data) -> int:
    p = PUBLIC / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    s = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    p.write_text(s, encoding="utf-8")
    return len(s.encode("utf-8"))


def _next_month(ym: str) -> str:
    y, mo = int(ym[:4]), int(ym[4:6])
    return f"{y + (mo == 12)}{1 if mo == 12 else mo + 1:02d}"


def windows(ws: set) -> list | None:
    """A row's validity windows, sorted, with windows that touch joined; None when it holds in every period."""
    ws = sorted(ws, key=lambda w: (w[0] or "", w[1] or "999999"))
    if ws == [(None, None)]:
        return None
    out: list[list] = []
    for f, t in ws:
        if out and out[-1][1] and f and len(out[-1][1]) >= 6 and len(f) >= 6 and (f[:6] <= out[-1][1][:6] or f[:6] == _next_month(out[-1][1])):
            out[-1][1] = None if t is None else max(out[-1][1], t)
        else:
            out.append([f, t])
    return out


def merge(rs: list, tree: dict | None) -> list:
    """One row per (code or range, label): [lo, hi, label, windows, level]; a tree's own codes join those the label pack
    does not list (chapters and groups)."""
    d: dict = {}
    for lo, hi, lab, vf, vt in rs:
        d.setdefault((lo, hi, lab), set()).add((vf, vt))
    have = {k[0] for k in d}
    for code, (lab, level, parent, vf, vt) in (tree or {}).items():
        if code not in have:
            d.setdefault((code, code, lab), set()).add((vf, vt))
    levels = {code: v[1] for code, v in (tree or {}).items()}
    rows = [[lo, hi, lab, windows(ws), levels.get(lo) if lo == hi and lo in levels else None] for (lo, hi, lab), ws in d.items()]
    rows.sort(key=lambda r: (r[0], r[1], (r[3] or [[""]])[0][0] or "", r[2] or ""))
    for r in rows:
        while r and r[-1] is None:
            r.pop()
    return rows


def key_span(lo: str, hi: str, limit: int = 80) -> list[str] | None:
    """The code-index keys a range of codes spans, or None when it spans more than ``limit`` (it goes to the wide file)."""
    a, b = key(lo), key(hi)
    if len(lo) != len(hi) or not re.fullmatch(r"[0-9A-Z]{2}", a + "") or not re.fullmatch(r"[0-9A-Z]{2}", b + ""):
        return None
    ia, ib = CHARS.index(a[0]) * 36 + CHARS.index(a[1]), CHARS.index(b[0]) * 36 + CHARS.index(b[1])
    if ib < ia or ib - ia >= limit:
        return None
    return [CHARS[i // 36] + CHARS[i % 36] for i in range(ia, ib + 1)]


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
    # the role each declaration gives the column (entity.property, e.g. death.cause), kept so a page can say what the
    # column records; an older map without the column gives none
    has_role = "role" in {c["name"] for c in m.rows("vocabulary_members", "SELECT name FROM pragma_table_info('vocabulary_members')")}
    sql = "SELECT vocabulary, dataset, column_name, first_year, last_year" + (", role" if has_role else ", NULL AS role") + " FROM vocabulary_members ORDER BY dataset, column_name"
    for r in m.rows("vocabulary_members", sql):
        e = merged[r["vocabulary"]].setdefault((r["dataset"], r["column_name"]), [r["dataset"], r["column_name"], None, None, r["dataset"] in known, []])
        if r["role"] and r["role"] not in e[5]:
            e[5].append(r["role"])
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

    codeidx: dict = defaultdict(lambda: defaultdict(list))  # key -> code -> [vi, ri, ...]
    spans: dict = defaultdict(list)  # key -> [[vi, ri, lo, hi], ...]
    wide = []
    words: dict = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))  # key -> token -> vi -> [ri]
    listing, size, nrows, nranges = [], 0, 0, 0
    for i, v in enumerate(vocabs):
        vid = v["vocabulary"]
        tree = vid if vid in trees else None
        rs = merge(rows.get(vid, []), trees.get(vid))
        nrows += len(rs)
        listing.append([slug(vid), v["label"] or vid, v["scope"], v["system"], v["kind"], len(rs), tree, len(members.get(vid, []))])
        sl = slug(vid)
        size += dump(f"v/{sl}.json", {"vocabulary": vid, "label": v["label"] or vid, "scope": v["scope"], "system": v["system"],
                                      "kind": v["kind"], "rows": rs[:CHUNK], "columns": members.get(vid, []), "tree": tree,
                                      "unlabelled": unlabelled.get(vid)})
        for n in range(1, (len(rs) + CHUNK - 1) // CHUNK):
            size += dump(f"r/{sl}/{n}.json", rs[n * CHUNK:(n + 1) * CHUNK])
        for ri, r in enumerate(rs):
            lo, hi, lab = r[0], r[1], r[2]
            if lo != hi:
                nranges += 1
                ks = key_span(lo, hi)
                if ks is None:
                    wide.append([i, ri, lo, hi])
                else:
                    for k in ks:
                        spans[k].append([i, ri, lo, hi])
            else:
                codeidx[key(lo)][lo].extend((i, ri))
            for t in tokens(lab):
                words[t[:3]][t][i].append(ri)
    size += dump("vocabularies.json", listing)
    for k in set(codeidx) | set(spans):
        size += dump(f"c/{k}.json", {"c": codeidx.get(k, {}), "r": spans.get(k, [])})
    size += dump("c/wide.json", wide)
    ntok = 0
    for k, toks in words.items():
        out = {}
        for t, per in toks.items():
            parts = []
            for vi, ris in sorted(per.items()):
                prev, enc = 0, []
                for ri in ris:
                    enc.append(b36(ri - prev))
                    prev = ri
                parts.append(b36(vi) + ":" + ",".join(enc))
            out[t] = ";".join(parts)
        ntok += len(out)
        size += dump(f"t/{k}.json", out)
    for s, t in trees.items():
        size += dump(f"tree/{s}.json", t)
    summary = {"present": True, "vocabularies": len(listing), "rows": nrows, "codes": sum(len(e) for e in codeidx.values()),
               "ranges": nranges, "words": ntok, "chunk": CHUNK, "trees": sorted(trees),
               "unlabelled": len(unlabelled), "bytes": size}
    write("codes.json", summary)
    return summary
