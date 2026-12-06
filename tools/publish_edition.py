"""Publish an edition of the encyclopedia: the current pegasus_data map, as a GitHub Release.

Runs on the author's machine, in the ``pegasus`` conda env (it imports pegasus_data):

    C:/Users/Galaxy/miniconda3/envs/pegasus/python.exe tools/publish_edition.py [--dry-run] [--replace] [--force]

It is safe to run at any time: when the map and the codes hold exactly what the latest edition holds, it publishes
nothing and says so (step 3). Only a change of content makes an edition; a rebuild of the same content does not.

1. builds the map through pegasus_data (``_compendium.compendium(out, codes="internal")``): the home's default map plus
   DATASUS's own small code lists with their labels (the large external classifications stay out; +0.5 MB, ~4 min);
2. gzips it;
   and the codes behind the code lookup, through pegasus_data's own readers (``export_codes.py``, ``codes.sqlite.gz``);
3. hashes the content of both (every table's rows, in a fixed order; the map's build time, crawl time and file-time
   fingerprint left out, since they change on every rebuild) and compares it with the latest edition's
   ``content_sha256``: equal means nothing to publish (an edition from before the hash is compared by hashing its own
   release assets the same way);
4. writes ``edition/edition.json`` (pegasus_data commit, map build time, schema version, table row counts, digests);
5. commits that file, tags ``edition-YYYY-MM-DD``, pushes, and creates the release with ``map.sqlite.gz`` attached.

The map lives in the release, not in git: a 30 MB file per edition would bloat the history, and a release is citable.
A second edition on the same day is tagged ``edition-YYYY-MM-DD.2`` (then ``.3``); ``--replace`` re-publishes the latest
of today's editions instead (the asset is replaced in place, the tag moved to the new commit).
"""

from __future__ import annotations

import argparse
import datetime as dt
import gzip
import hashlib
import json
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
EDITION_DIR = REPO / "edition"


def run(*cmd: str, cwd: Path = REPO, check: bool = True) -> str:
    out = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8")
    if check and out.returncode != 0:
        sys.exit(f"{' '.join(cmd)} failed:\n{out.stdout}\n{out.stderr}")
    return out.stdout.strip()


def schema_version(db: sqlite3.Connection) -> str:
    """A digest of the map's tables and columns: it changes exactly when the shape a renderer reads changes."""
    parts = []
    for (name,) in db.execute(
        "SELECT name FROM sqlite_master WHERE type IN ('table','view') AND name NOT LIKE 'sqlite_%' ORDER BY name"
    ):
        cols = [r[1] for r in db.execute(f'PRAGMA table_info("{name}")')]
        parts.append(f"{name}({','.join(cols)})")
    return hashlib.sha256("\n".join(parts).encode()).hexdigest()[:12]


#: meta keys that change on every rebuild of the same content
VOLATILE_META = {"generated_at", "crawl_last_seen", "fingerprint"}


def content_digest(path: Path) -> str:
    """A digest of what a SQLite file holds: each table's name, columns and rows (sorted), never the file's bytes,
    which differ between two builds of the same content."""
    db = sqlite3.connect(path)
    h = hashlib.sha256()
    for (name,) in db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"):
        cols = [r[1] for r in db.execute(f'PRAGMA table_info("{name}")')]
        h.update(f"\x00{name}({','.join(cols)})".encode())
        rows = db.execute(f'SELECT * FROM "{name}"').fetchall()
        if name == "meta":
            rows = [r for r in rows if r[0] not in VOLATILE_META]
        for line in sorted(json.dumps(r, ensure_ascii=False, default=str) for r in rows):
            h.update(line.encode())
            h.update(b"\n")
    db.close()
    return h.hexdigest()


def combined(map_digest: str, codes_digest: str) -> str:
    return hashlib.sha256(f"map:{map_digest}\ncodes:{codes_digest}".encode()).hexdigest()


def latest_edition() -> dict | None:
    """The latest published edition's record (its release's edition.json), with its content digest; None if none."""
    tags = [t for t in run("git", "ls-remote", "--tags", "origin", "edition-*").split() if t.startswith("refs/tags/edition-")]
    names = sorted({t[10:].removesuffix("^{}") for t in tags},
                   key=lambda t: (t.split(".")[0], int(t.split(".")[1]) if "." in t else 1))
    if not names:
        return None
    tag = names[-1]
    with tempfile.TemporaryDirectory(prefix="pegasus-latest-") as d:
        run("gh", "release", "download", tag, "-p", "edition.json", "-D", d)
        rec = json.loads((Path(d) / "edition.json").read_text(encoding="utf-8"))
        if not rec.get("content_sha256"):  # an edition from before the content digest: hash its own assets
            run("gh", "release", "download", tag, "-p", "map.sqlite.gz", "-p", "codes.sqlite.gz", "-D", d)
            digests = []
            for a in ("map", "codes"):
                plain = Path(d) / f"{a}.sqlite"
                with gzip.open(Path(d) / f"{a}.sqlite.gz", "rb") as f, plain.open("wb") as g:
                    shutil.copyfileobj(f, g)
                digests.append(content_digest(plain))
            rec["content_sha256"] = combined(*digests)
    rec.setdefault("edition", tag)
    return rec


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dry-run", action="store_true", help="write edition/ and the archive, publish nothing")
    ap.add_argument("--replace", action="store_true", help="re-publish today's edition")
    ap.add_argument("--force", action="store_true", help="publish even when the content equals the latest edition's")
    args = ap.parse_args()

    import pegasus_data
    from pegasus_data._compendium import compendium
    pkg_root = Path(pegasus_data.__file__).resolve().parents[2]
    commit = run("git", "rev-parse", "HEAD", cwd=pkg_root)
    dirty = bool(run("git", "status", "--porcelain", "--untracked-files=no", cwd=pkg_root))

    # a second edition on one day is edition-YYYY-MM-DD.2 (and so on): the earlier one stays, citable and comparable;
    # --replace re-publishes the latest of today's instead
    day = f"edition-{dt.date.today().isoformat()}"
    today = [t for t in run("git", "tag", "-l", f"{day}*").split() if t == day or t.startswith(day + ".")]
    latest = max(today, key=lambda t: int(t.split(".")[-1]) if t != day else 1, default=None)
    if args.replace:
        tag = latest or day
    elif latest:
        tag = f"{day}.{(int(latest.split('.')[-1]) if latest != day else 1) + 1}"
    else:
        tag = day

    work = Path(tempfile.mkdtemp(prefix="pegasus-edition-"))
    snapshot = work / "map.sqlite"
    compendium(snapshot, codes="internal")
    db = sqlite3.connect(snapshot)
    meta = dict(db.execute("SELECT key, value FROM meta"))
    tables = {
        name: db.execute(f'SELECT COUNT(*) FROM "{name}"').fetchone()[0]
        for (name,) in db.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
        )
    }
    version = schema_version(db)
    db.close()

    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from export_codes import export
    codes = work / "codes.sqlite"
    codes_summary = export(snapshot, codes)
    codes_archive = work / "codes.sqlite.gz"
    with codes.open("rb") as f, gzip.open(codes_archive, "wb", compresslevel=9) as g:
        shutil.copyfileobj(f, g)

    map_digest, codes_digest = content_digest(snapshot), content_digest(codes)
    content = combined(map_digest, codes_digest)
    last = latest_edition()
    if last and last.get("content_sha256") == content and not (args.force or args.replace):
        print(f"Nothing to publish: the map and the codes hold what {last['edition']} holds (content {content[:12]}).")
        shutil.rmtree(work, ignore_errors=True)
        return

    archive = work / "map.sqlite.gz"
    with snapshot.open("rb") as f, gzip.open(archive, "wb", compresslevel=9) as g:
        shutil.copyfileobj(f, g)
    sha = hashlib.sha256(snapshot.read_bytes()).hexdigest()

    edition = {
        "edition": tag,
        "date": dt.date.today().isoformat(),
        "published_at": dt.datetime.now(dt.UTC).isoformat(timespec="seconds"),
        "content_sha256": content,
        "previous": last and last.get("edition"),
        "pegasus_data": {
            "repository": "https://github.com/LeviMelo/pegasus_data",
            "commit": commit,
            "uncommitted_changes": dirty,
        },
        "map": {
            "generated_at": meta.get("generated_at"),
            "crawl_last_seen": meta.get("crawl_last_seen"),
            "fingerprint": meta.get("fingerprint"),
            "options": json.loads(meta.get("options") or "{}"),
            "schema_version": version,
            "sha256": sha,
            "content_sha256": map_digest,
            "bytes": snapshot.stat().st_size,
            "asset": "map.sqlite.gz",
            "asset_bytes": archive.stat().st_size,
            "tables": tables,
        },
        "codes": {**codes_summary, "asset": "codes.sqlite.gz", "bytes": codes.stat().st_size,
                  "asset_bytes": codes_archive.stat().st_size,
                  "sha256": hashlib.sha256(codes.read_bytes()).hexdigest(), "content_sha256": codes_digest},
    }
    EDITION_DIR.mkdir(exist_ok=True)
    (EDITION_DIR / "edition.json").write_text(json.dumps(edition, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{tag}: map ({snapshot.stat().st_size / 1e6:.1f} MB, gz {archive.stat().st_size / 1e6:.1f} MB),"
          f" pegasus_data {commit[:8]}{' + uncommitted changes' if dirty else ''}, schema {version}")
    print(f"archive: {archive}")
    if args.dry_run:
        return

    run("git", "add", "edition/edition.json")
    if run("git", "diff", "--cached", "--name-only"):
        run("git", "commit", "-m", f"Edition {tag[8:]}: map of pegasus_data {commit[:8]}\n\n"
            "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>")
    force = ["-f"] if args.replace else []
    run("git", "tag", *force, tag)
    run("git", "push", "origin", "HEAD")
    run("git", "push", *force, "origin", tag)
    notes = (f"Map of pegasus_data at {commit[:8]}{' (with uncommitted changes)' if dirty else ''}, "
             f"built {meta.get('generated_at')}. Schema {version}. "
             f"{tables.get('datasets', 0)} datasets, {tables.get('systems', 0)} systems, "
             f"{tables.get('dataset_variables', 0)} dataset columns.")
    exists = run("gh", "release", "view", tag, check=False)
    if exists:
        run("gh", "release", "upload", tag, str(archive), str(codes_archive), str(EDITION_DIR / "edition.json"), "--clobber")
        run("gh", "release", "edit", tag, "--notes", notes)
    else:
        run("gh", "release", "create", tag, str(archive), str(codes_archive), str(EDITION_DIR / "edition.json"),
            "--title", f"Edition {tag[8:]}", "--notes", notes, "--latest")
    print(run("gh", "release", "view", tag, "--json", "url", "-q", ".url"))


if __name__ == "__main__":
    main()
