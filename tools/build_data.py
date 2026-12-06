"""Turn an edition's map into the JSON the site is built from.

    python tools/build_data.py                    # download the latest edition's map from the GitHub release
    python tools/build_data.py --map PATH         # a local map (.sqlite or .sqlite.gz)

Standard library only. Tables are read by name: when one is absent, the pages that need it say so (``missing`` in
``edition.json``) instead of failing. Nothing here interprets meaning: every value shown comes from the map as is.
"""

from __future__ import annotations

import argparse
import gzip
import json
import os
import re
import shutil
import sqlite3
import sys
import unicodedata
import urllib.request
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from connections import Connections  # noqa: E402
import codes as codes_mod  # noqa: E402
import context as context_mod  # noqa: E402
import diff as diff_mod  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
OUT = REPO / "src" / "data" / "generated"
CACHE = REPO / ".cache"
GH_REPO = os.environ.get("GITHUB_REPOSITORY", "LeviMelo/pegasus-encyclopedia")

# The order of the evidence ladder shown on the site, strongest first (DESIGN §1, §5).
MAX_INLINE = 400

LADDER = ["layout_doc", "def", "manual", "web", "inferred", "undocumented"]


def token() -> str | None:
    """GITHUB_TOKEN in CI; on the author's machine the gh CLI's token, so listing releases is not rate-limited."""
    if os.environ.get("GITHUB_TOKEN"):
        return os.environ["GITHUB_TOKEN"]
    try:
        import subprocess
        return subprocess.run(["gh", "auth", "token"], capture_output=True, text=True, timeout=20).stdout.strip() or None
    except (OSError, subprocess.SubprocessError):
        return None


def gh(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json", "User-Agent": "pegasus-encyclopedia-build"})
    tok = token()
    if tok:
        req.add_header("Authorization", f"Bearer {tok}")
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


def releases() -> list[dict]:
    try:
        data = json.loads(gh(f"https://api.github.com/repos/{GH_REPO}/releases?per_page=100"))
    except Exception as e:  # noqa: BLE001 - offline local build: the editions page says it could not list them
        print(f"could not list releases: {e}", file=sys.stderr)
        return []
    return sorted((r for r in data if r["tag_name"].startswith("edition-") and not r.get("draft")),
                  key=lambda r: r["tag_name"], reverse=True)


def download(url: str, target: Path) -> None:
    print(f"downloading {target.name}")
    req = urllib.request.Request(url, headers={"Accept": "application/octet-stream", "User-Agent": "pegasus-encyclopedia-build"})
    if token():
        req.add_header("Authorization", f"Bearer {token()}")
    with urllib.request.urlopen(req, timeout=600) as r, target.open("wb") as f:
        shutil.copyfileobj(r, f)


def plain(path: Path) -> Path:
    """A .gz unpacked beside itself in the cache (once); a plain file as it is."""
    if path.suffix != ".gz":
        return path
    CACHE.mkdir(exist_ok=True)
    out = CACHE / path.name[:-3]
    if not out.is_file() or out.stat().st_mtime < path.stat().st_mtime:
        with gzip.open(path, "rb") as g, out.open("wb") as f:
            shutil.copyfileobj(g, f)
    return out


def edition_diff(m: Map, edition: dict | None, found: list[dict], previous: Path | None) -> dict:
    """What changed since the edition before this one (the newest release older than this edition's tag)."""
    tag = (edition or {}).get("edition")
    older = [r for r in found if tag and r["tag_name"] < tag]
    prev_tag = older[0]["tag_name"] if older else None
    if previous is None and older:
        assets = {a["name"]: a for a in older[0]["assets"]}
        if "map.sqlite.gz" in assets:
            target = CACHE / f"{prev_tag}-{assets['map.sqlite.gz']['id']}.sqlite.gz"
            CACHE.mkdir(exist_ok=True)
            if not target.is_file():
                download(assets["map.sqlite.gz"]["url"], target)
            previous = plain(target)
    if previous is None:
        return {"current": tag, "previous": None}
    prev = sqlite3.connect(previous)
    try:
        return {"current": tag, "previous": prev_tag or previous.name, **diff_mod.diff(m.db, prev)}
    finally:
        prev.close()


def fetch_latest(found: list[dict]) -> tuple[Path, dict | None]:
    if not found:
        sys.exit("no edition release found; publish one with tools/publish_edition.py or pass --map")
    rel = found[0]
    assets = {a["name"]: a for a in rel["assets"]}
    CACHE.mkdir(exist_ok=True)
    # keyed by the asset's id: a re-published edition keeps its tag but gets a new asset
    target = CACHE / f"{rel['tag_name']}-{assets['map.sqlite.gz']['id']}.sqlite.gz"
    if not target.is_file():
        download(assets["map.sqlite.gz"]["url"], target)
    codes_db = None
    if "codes.sqlite.gz" in assets:
        ctarget = CACHE / f"{rel['tag_name']}-{assets['codes.sqlite.gz']['id']}.codes.sqlite.gz"
        if not ctarget.is_file():
            download(assets["codes.sqlite.gz"]["url"], ctarget)
        codes_db = plain(ctarget)
    edition = None
    if "edition.json" in assets:
        req = urllib.request.Request(assets["edition.json"]["browser_download_url"], headers={"User-Agent": "pegasus-encyclopedia-build"})
        with urllib.request.urlopen(req, timeout=60) as r:
            edition = json.loads(r.read())
    return target, edition, codes_db


def open_map(path: Path) -> sqlite3.Connection:
    if path.suffix == ".gz":
        plain = CACHE / (path.name[:-3] if path.parent != CACHE else path.stem)
        if not plain.is_file() or plain.stat().st_mtime < path.stat().st_mtime:
            CACHE.mkdir(exist_ok=True)
            with gzip.open(path, "rb") as g, plain.open("wb") as f:
                shutil.copyfileobj(g, f)
        path = plain
    db = sqlite3.connect(f"file:{path.as_posix()}?mode=ro", uri=True)
    db.row_factory = sqlite3.Row
    return db


def fold(s: str) -> str:
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()


def slugify(names: list[str]) -> dict[str, str]:
    """A lower-case ASCII slug per name, unique even where two names differ only in case or accents (the build may
    run on a case-insensitive file system)."""
    out: dict[str, str] = {}
    taken: set[str] = set()
    for name in sorted(names):
        base = re.sub(r"[^a-z0-9_]+", "-", fold(name).lower()).strip("-") or "column"
        slug, n = base, 2
        while slug in taken:
            slug, n = f"{base}-{n}", n + 1
        taken.add(slug)
        out[name] = slug
    return out


def jl(v):
    if v is None or v == "":
        return None
    try:
        return json.loads(v)
    except (TypeError, ValueError):
        return v


def write(rel: str, data) -> None:
    p = OUT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


class Map:
    def __init__(self, db: sqlite3.Connection):
        self.db = db
        self.tables = {r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type IN ('table','view')")}
        self.missing: set[str] = set()

    def rows(self, table: str, sql: str | None = None, args=()) -> list[dict]:
        if table not in self.tables:
            self.missing.add(table)
            return []
        return [dict(r) for r in self.db.execute(sql or f'SELECT * FROM "{table}"', args)]


def build(m: Map, edition: dict | None, found: list[dict], codes_db: Path | None = None, previous: Path | None = None) -> None:
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)

    systems = m.rows("systems", "SELECT * FROM systems ORDER BY code")
    datasets = m.rows("datasets", "SELECT * FROM datasets ORDER BY code")
    for d in datasets:
        d["gotchas"] = jl(d.get("gotchas")) or []
        d["split_by"] = jl(d.get("split_by")) or []

    variables = {(v["system"], v["name"]): v for v in m.rows("variables")}
    dsvars = defaultdict(list)
    for r in m.rows("dataset_variables", "SELECT * FROM dataset_variables ORDER BY dataset, name"):
        r["codelists"] = jl(r.get("codelists"))
        dsvars[r["dataset"]].append(r)
    validity = defaultdict(lambda: defaultdict(list))
    for r in m.rows("field_validity", "SELECT * FROM field_validity ORDER BY dataset, field, year_from"):
        validity[r["dataset"]][r["field"]].append([r["year_from"], r["year_to"], r["current"], jl(r["bridged"]) or []])
    coverage = defaultdict(list)
    for r in m.rows("coverage", "SELECT dataset, year, uf, files FROM coverage ORDER BY dataset, year, uf"):
        coverage[r["dataset"]].append([r["year"], r["uf"], r["files"]])
    generations = defaultdict(list)
    for r in m.rows("schema_generations", "SELECT * FROM schema_generations ORDER BY dataset, year_min, year_max"):
        r["added"], r["dropped"] = jl(r["added"]) or [], jl(r["dropped"]) or []
        generations[r["dataset"]].append(r)
    keys = {k["name"]: {**k, "caveats": jl(k.get("caveats")) or []} for k in m.rows("join_keys")}
    members = defaultdict(list)
    for r in m.rows("join_key_members"):
        members[r["key"]].append(r)
    how = {(e["kind"], e["name"]): e["how"] for e in m.rows("entries", "SELECT kind, name, how FROM entries WHERE kind IN ('dataset','variable')")}

    # code -> label lists, when the edition's map carries them (the map's optional `codes` table); lists longer than
    # MAX_INLINE are classifications too large to print on a page.
    code_lists: dict[str, list] = defaultdict(list)
    if "codes" in m.tables:
        for r in m.db.execute("SELECT codelist, code, label, valid_from, valid_to FROM codes ORDER BY codelist, code, valid_from"):
            code_lists[r[0]].append([r[1], r[2], r[3], r[4]])

    def inline(ids) -> dict:
        return {i: code_lists[i] for i in sorted({x for x in ids if x}) if 0 < len(code_lists.get(i, ())) <= MAX_INLINE}

    names = sorted({n for (_, n) in variables})
    slugs = slugify(names)

    dsname = {d["code"]: d["translated_name"] or d["official_name"] for d in datasets}
    conn = Connections(m, {d["code"] for d in datasets})
    conn_counts = conn.build(write, dsname)
    for vid, codes_ in conn.vocab_codes.items():  # a column's own code list, with readable labels
        code_lists.setdefault(vid, codes_)

    # datasets -------------------------------------------------------------------------------------------------
    index = []
    for d in datasets:
        code = d["code"]
        cols = []
        for r in dsvars.get(code, []):
            v = variables.get((r["system"], r["name"]), {})
            cols.append({
                "name": r["name"], "slug": slugs.get(r["name"]), "system": r["system"],
                "official_name": v.get("official_name"), "translated_name": v.get("translated_name"),
                "description": v.get("description"), "source": v.get("source") or "undocumented",
                "source_ref": v.get("source_ref"), "reasoning": v.get("reasoning"),
                "code_system": v.get("code_system"), "codelist": v.get("codelist"), "codelists": r.get("codelists"),
                "type": v.get("physical_type"), "width": v.get("width"), "filled": r.get("filled"),
                "vocab": conn.by_dataset[code]["vocab"].get(r["name"], []) if conn.present else None,
                "subjects": conn.by_dataset[code]["column_subjects"].get(r["name"], []) if conn.present else None,
            })
        keyed = []
        for kname, ms in members.items():
            mine = [x for x in ms if x["dataset"] == code]
            if mine:
                k = keys.get(kname, {"name": kname})
                keyed.append({**k, "column": mine[0]["column_name"], "rows_per_key": mine[0]["rows_per_key"],
                              "note": mine[0]["note"],
                              "others": [{"dataset": x["dataset"], "column": x["column_name"], "rows_per_key": x["rows_per_key"]}
                                         for x in ms if x["dataset"] != code]})
        sources = defaultdict(int)
        for c in cols:
            sources[c["source"]] += 1
        entry = {**d, "columns": cols, "coverage": coverage.get(code, []), "layouts": generations.get(code, []),
                 "validity": validity.get(code, {}), "join_keys": keyed, "how": how.get(("dataset", code)),
                 "sources": dict(sources),
                 "codes": inline([*(i for c in cols for i in (c["codelists"] or (c["codelist"] or "").split(","))),
                                  *(x["vocabulary"] for c in cols for x in (c["vocab"] or []))]),
                 "connections": {"present": conn.present,
                                 "subjects": sorted(set(conn.by_dataset[code]["subjects"])) if conn.present else [],
                                 "links": conn.by_dataset[code]["links"] if conn.present else []}}
        write(f"datasets/{code}.json", entry)
        index.append({k: d.get(k) for k in ("code", "system", "short_code", "official_name", "translated_name",
                                            "what_one_row_is", "status", "confidence", "files", "year_min", "year_max",
                                            "ufs", "generations", "columns_total", "columns_described")}
                     | {"sources": dict(sources)})
    write("datasets.json", index)

    by_system = defaultdict(list)
    for d in index:
        by_system[d["system"]].append(d["code"])
    write("systems.json", [{**s, "dataset_codes": by_system.get(s["code"], [])} for s in systems])

    # variables ------------------------------------------------------------------------------------------------
    sys_of_ds = defaultdict(list)
    for code, rs in dsvars.items():
        for r in rs:
            sys_of_ds[(r["system"], r["name"])].append(code)
    vindex = []
    defs_by_name = defaultdict(list)
    for (system, name), v in sorted(variables.items()):
        defs_by_name[name].append(v)
    for name in names:
        defs = defs_by_name[name]
        occ = []
        for v in defs:
            for code in sorted(sys_of_ds.get((v["system"], name), [])):
                r = next(x for x in dsvars[code] if x["name"] == name)
                occ.append({"dataset": code, "dataset_name": dsname.get(code), "system": v["system"],
                            "filled": r.get("filled"), "codelists": r.get("codelists"),
                            "years": validity.get(code, {}).get(name, [])})
        write(f"variables/{slugs[name]}.json", {"name": name, "slug": slugs[name], "definitions": defs,
                                                  "occurrences": occ, "how": how.get(("variable", name)),
                                                  "codes": inline([*(i for v in defs for i in (v["codelist"] or "").split(",")),
                                                                   *(i for o in occ for i in (o["codelists"] or []))])})
        best = min(defs, key=lambda v: LADDER.index(v["source"]) if v["source"] in LADDER else 99)
        vindex.append({"name": name, "slug": slugs[name], "title": best.get("translated_name") or best.get("official_name"),
                       "source": best.get("source"), "datasets": len(occ), "systems": sorted({v["system"] for v in defs})})
    write("variables.json", vindex)

    # edition, counts ------------------------------------------------------------------------------------------
    counts = {
        "systems": len(systems), "datasets": len(datasets), "variables": len(variables), "variable_names": len(names),
        "dataset_columns": sum(len(v) for v in dsvars.values()),
        "dataset_columns_described": sum(d.get("columns_described") or 0 for d in datasets),
        "sources": {s: sum(1 for v in variables.values() if (v["source"] or "undocumented") == s) for s in LADDER},
    }
    meta = dict((r["key"], r["value"]) for r in m.rows("meta"))
    counts["connections"] = conn_counts
    write("edition_diff.json", edition_diff(m, edition, found, previous))
    write("join_keys.json", [{**k, "members": members.get(n, [])} for n, k in sorted(keys.items())])
    counts["codes"] = codes_mod.build(m, codes_db, write)
    counts["context"] = context_mod.build(m, write)
    write("edition.json", {"edition": edition, "map_meta": meta, "counts": counts, "missing": sorted(m.missing),
                           "tables": sorted(m.tables)})
    write("editions.json", [{"tag": r["tag_name"], "name": r["name"], "published_at": r["published_at"],
                             "url": r["html_url"], "body": r.get("body"),
                             "assets": [{"name": a["name"], "size": a["size"], "url": a["browser_download_url"]}
                                        for a in r["assets"]]} for r in found])
    print(json.dumps(counts, indent=1), "\nmissing tables:", sorted(m.missing) or "none")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--map", type=Path, help="a local map (.sqlite or .sqlite.gz) instead of the latest release")
    ap.add_argument("--previous", type=Path, help="a local map to compare against instead of the previous release")
    ap.add_argument("--codes", type=Path, help="a local codes.sqlite(.gz) (tools/export_codes.py) to go with --map")
    args = ap.parse_args()
    codes_db = None
    found = releases()
    edition = None
    local = REPO / "edition" / "edition.json"
    if args.map:
        path = args.map
        if local.is_file():
            edition = json.loads(local.read_text(encoding="utf-8"))
        if args.codes:
            codes_db = plain(args.codes)
    else:
        path, edition, codes_db = fetch_latest(found)
    build(Map(open_map(path)), edition, found, codes_db, plain(args.previous) if args.previous else None)


if __name__ == "__main__":
    main()
