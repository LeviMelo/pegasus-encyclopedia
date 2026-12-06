"""The codes behind the code lookup, as pegasus_data reads them, for one edition's map (pegasus env).

    C:/Users/Galaxy/miniconda3/envs/pegasus/python.exe tools/export_codes.py MAP.sqlite OUT.sqlite

Every row comes from pegasus_data's own readers at the checkout's commit, never from a second reading of its files:

- the canonical classifications (ICD-10, SIGTAP, CBO 2002, the IBGE municipalities, ...): ``CLASSIFICATIONS[v].read()``;
- a system's code table (``SIHSUS:SEXO``): the label pack's rows that system reads, its own and the shared ones
  (``labelpack._scoped_rows``), with their validity windows and code ranges. A table that system holds no row of is
  read by pegasus_data only as a borrow, which it refuses unless asked: the lookup lists it as unlabelled, never
  with another system's labels;
- the hierarchies of ICD-10, SIGTAP, CBO 2002 and CNAE 2.0 (``code_structures.code_structure``).

The column-scope vocabularies (DATASUS's small inline lists) are in the map itself (``vocabulary_codes``).
"""

from __future__ import annotations

import sqlite3
import sys
from pathlib import Path

SCHEMA = """
CREATE TABLE codes (vocabulary TEXT, code_lo TEXT, code_hi TEXT, label TEXT, valid_from TEXT, valid_to TEXT);
CREATE TABLE unlabelled (vocabulary TEXT PRIMARY KEY, reason TEXT);
CREATE TABLE trees (structure TEXT, code TEXT, label TEXT, level TEXT, parent TEXT, valid_from TEXT, valid_to TEXT);
"""
TREES = ("ICD10", "SIGTAP", "CBO2002", "CNAE20")


def export(map_path: Path, out: Path) -> dict:
    from pegasus_data.labelpack import _scoped_rows
    from pegasus_data.persist.reference import CLASSIFICATIONS
    from pegasus_data.semantics.code_structures import code_structure

    m = sqlite3.connect(map_path)
    vocabs = m.execute("SELECT vocabulary, scope, system, codelist FROM vocabularies WHERE scope != 'column'").fetchall()
    m.close()
    out.unlink(missing_ok=True)
    db = sqlite3.connect(out)
    db.executescript(SCHEMA)
    n = {"canonical": 0, "system": 0, "unlabelled": 0, "rows": 0}
    for vocab, scope, system, codelist in vocabs:
        if scope == "canonical":
            if vocab not in CLASSIFICATIONS:
                db.execute("INSERT INTO unlabelled VALUES (?,?)", (vocab, "no canonical table in this pegasus_data"))
                n["unlabelled"] += 1
                continue
            t = CLASSIFICATIONS[vocab].read()
            rows = [(vocab, str(c), str(c), lab, None, None) for c, lab in zip(t["code"].to_pylist(), t["label"].to_pylist())]
            n["canonical"] += 1
        else:
            t = _scoped_rows(str(codelist).upper(), str(system).upper())
            if t is None or not t.num_rows:
                db.execute("INSERT INTO unlabelled VALUES (?,?)", (vocab, "the label pack holds no row of this table"))
                n["unlabelled"] += 1
                continue
            owners = {str(s or "").upper() for s in t["system"].to_pylist()}
            if not owners & {str(system).upper(), ""}:
                db.execute("INSERT INTO unlabelled VALUES (?,?)",
                           (vocab, "only other systems' copies are held, which pegasus_data does not lend"))
                n["unlabelled"] += 1
                continue
            rows = [(vocab, lo, hi, lab, vf or None, vt or None) for lo, hi, lab, vf, vt in zip(
                t["code_lo"].to_pylist(), t["code_hi"].to_pylist(), t["label"].to_pylist(),
                t["valid_from"].to_pylist(), t["valid_to"].to_pylist())]
            n["system"] += 1
        db.executemany("INSERT INTO codes VALUES (?,?,?,?,?,?)", rows)
        n["rows"] += len(rows)
    for s in TREES:
        t = code_structure(s)
        db.executemany("INSERT INTO trees VALUES (?,?,?,?,?,?,?)", [
            (s, r["code"], r["label"], r.get("level"), r.get("parent"), r.get("valid_from"), r.get("valid_to"))
            for r in t.to_pylist()])
    db.execute("CREATE INDEX ix_codes ON codes(vocabulary)")
    db.commit()
    db.execute("VACUUM")
    db.close()
    return n


if __name__ == "__main__":
    print(export(Path(sys.argv[1]), Path(sys.argv[2])))
