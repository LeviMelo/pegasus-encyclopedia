"""What changed between two editions' maps: datasets and columns added or removed, descriptions and English names
gained or lost, and the row count of every table. Compares the maps themselves, nothing else."""

from __future__ import annotations

import sqlite3
from collections import defaultdict


def _q(db, sql):
    try:
        return db.execute(sql).fetchall()
    except sqlite3.Error:
        return []


def snapshot(db: sqlite3.Connection) -> dict:
    tables = [r[0] for r in _q(db, "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")]
    return {
        "datasets": {r[0]: r[1] for r in _q(db, "SELECT code, translated_name FROM datasets")},
        "columns": {(r[0], r[1]) for r in _q(db, "SELECT dataset, name FROM dataset_variables")},
        "variables": {(r[0], r[1]): (r[2], r[3]) for r in _q(db, "SELECT system, name, translated_name, COALESCE(source, 'undocumented') FROM variables")},
        "tables": {t: db.execute(f'SELECT COUNT(*) FROM "{t}"').fetchone()[0] for t in tables},
    }


def diff(cur: sqlite3.Connection, prev: sqlite3.Connection) -> dict:
    a, b = snapshot(prev), snapshot(cur)
    cols_added, cols_removed = defaultdict(list), defaultdict(list)
    for d, n in sorted(b["columns"] - a["columns"]):
        cols_added[d].append(n)
    for d, n in sorted(a["columns"] - b["columns"]):
        cols_removed[d].append(n)
    shared = a["variables"].keys() & b["variables"].keys()
    named = sorted(k for k in shared if b["variables"][k][0] and not a["variables"][k][0])
    unnamed = sorted(k for k in shared if a["variables"][k][0] and not b["variables"][k][0])
    described = sorted(k for k in shared if a["variables"][k][1] == "undocumented" and b["variables"][k][1] != "undocumented")
    undescribed = sorted(k for k in shared if a["variables"][k][1] != "undocumented" and b["variables"][k][1] == "undocumented")
    resourced = sorted(k for k in shared if a["variables"][k][1] != b["variables"][k][1] and k not in described and k not in undescribed)
    ds_shared = a["datasets"].keys() & b["datasets"].keys()
    return {
        "datasets_added": sorted(b["datasets"].keys() - a["datasets"].keys()),
        "datasets_removed": sorted(a["datasets"].keys() - b["datasets"].keys()),
        "datasets_named": sorted(d for d in ds_shared if b["datasets"][d] and not a["datasets"][d]),
        "datasets_renamed": [[d, a["datasets"][d], b["datasets"][d]] for d in sorted(ds_shared)
                             if a["datasets"][d] and b["datasets"][d] and a["datasets"][d] != b["datasets"][d]],
        "columns_added": dict(cols_added), "columns_removed": dict(cols_removed),
        "variables_named": [list(k) for k in named], "variables_unnamed": [list(k) for k in unnamed],
        "variables_described": [list(k) for k in described], "variables_undescribed": [list(k) for k in undescribed],
        "variables_source_changed": [[*k, a["variables"][k][1], b["variables"][k][1]] for k in resourced],
        "tables": {t: [a["tables"].get(t), b["tables"].get(t)] for t in sorted(a["tables"].keys() | b["tables"].keys())
                   if a["tables"].get(t) != b["tables"].get(t)},
    }
