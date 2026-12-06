"""The connections layer of the map (pegasus_data ADR-0264) as JSON for the site: subjects, vocabularies, links,
crosswalks, bridges, geography levels, open questions, the route graph and the sky.

Everything here is read from the map's own tables. The only composition the site does is the route graph: it puts the
map's declared connections (shared identifiers, judged linkages, shared canonical vocabularies and places) side by side
as edges between datasets, each edge keeping the kind the map gave it. Nothing is inferred from roles or curation.
"""

from __future__ import annotations

import json
import re
import unicodedata
from collections import defaultdict


def fold(s: str) -> str:
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()


def slug(s: str) -> str:
    return re.sub(r"[^a-z0-9_.]+", "-", fold(s).lower()).strip("-") or "x"


def jl(v):
    if v in (None, ""):
        return None
    try:
        return json.loads(v)
    except (TypeError, ValueError):
        return v


VERDICT_ORDER = {"viable": 0, "use with caution": 1, "stratified": 2, "not viable": 3}


def verdict_rank(v: str | None) -> int:
    v = v or ""
    return next((n for k, n in VERDICT_ORDER.items() if v.startswith(k)), 9)


class Connections:
    """Reads the connections tables; ``present`` is False when the edition's map predates them."""

    def __init__(self, m, dataset_codes: set[str]):
        self.m = m
        self.codes = dataset_codes
        self.present = "subjects" in m.tables
        # names a roles/links/events/aggregates row gives a dataset -> datasets.code
        self.name_to_code = {r["name"]: r["code"] for r in m.rows("dataset_names") if r.get("code")} if "dataset_names" in m.tables else {}
        for c in dataset_codes:
            self.name_to_code.setdefault(c, c)
        self.by_dataset: dict[str, dict] = defaultdict(lambda: {"subjects": [], "vocab": {}, "links": [], "column_subjects": defaultdict(list)})
        self.vocab_codes: dict[str, list] = defaultdict(list)
        self.vocab_label: dict[str, dict] = {}

    def code(self, name):
        return self.name_to_code.get(name)

    def rows(self, table, sql=None, args=()):
        return self.m.rows(table, sql, args) if table in self.m.tables else []

    # ------------------------------------------------------------------------------------------------------------
    def build(self, write, dsname: dict[str, str]) -> dict:
        if not self.present:
            return {"present": False}
        out: dict = {"present": True}

        # subjects -------------------------------------------------------------------------------------------------
        subjects = self.rows("subjects", "SELECT * FROM subjects ORDER BY datasets DESC, subject")
        members = self.rows("subject_members", "SELECT * FROM subject_members ORDER BY subject, dataset, column_name")
        by_subject = defaultdict(list)
        for r in members:
            code = r["dataset"] if r["dataset"] in self.codes else self.code(r["dataset"])
            r["code"] = code
            by_subject[r["subject"]].append(r)
            if code:
                self.by_dataset[code]["column_subjects"][r["column_name"]].append(
                    {"subject": r["subject"], "slug": slug(r["subject"]), "relation": r["relation"], "property": r["property"], "kind": r["kind"],
                     "personal": bool(r.get("personal_identifier")), "join_key": r.get("join_key"), "grain": r.get("grain"),
                     "as_of": r.get("as_of")})
        sindex = []
        for s in subjects:
            ms = by_subject.get(s["subject"], [])
            per_ds = defaultdict(list)
            uncovered = defaultdict(list)
            for r in ms:
                (per_ds[r["code"]] if r["code"] else uncovered[r["dataset"]]).append(
                    {k: r.get(k) for k in ("relation", "column_name", "role", "property", "kind", "model", "join_key",
                                           "grain", "as_of", "personal_identifier", "first_year", "last_year", "roles_file")})
            datasets = []
            for code, cols in sorted(per_ds.items(), key=lambda kv: (-len(kv[1]), kv[0])):
                yrs = [y for c in cols for y in (c["first_year"], c["last_year"]) if y]
                datasets.append({"dataset": code, "dataset_name": dsname.get(code), "columns": cols,
                                 "states": sum(c["relation"] == "states" for c in cols),
                                 "names": sum(c["relation"] == "names" for c in cols),
                                 "personal": sum(1 for c in cols if c["personal_identifier"]),
                                 "keys": sorted({c["join_key"] for c in cols if c["join_key"]}),
                                 "years": [min(yrs), max(yrs)] if yrs else None})
                self.by_dataset[code]["subjects"].append(s["subject"])
            entry = {**s, "slug": slug(s["subject"]), "datasets_list": datasets,
                     "uncovered": [{"name": k, "columns": len(v)} for k, v in sorted(uncovered.items())]}
            write(f"subjects/{entry['slug']}.json", entry)
            sindex.append({k: s.get(k) for k in ("subject", "kind", "what", "columns", "named_by", "datasets", "same_as")}
                          | {"slug": entry["slug"], "keys": sorted({k for d in datasets for k in d["keys"]})})
        write("subjects.json", sindex)
        out["subjects"] = len(sindex)

        # vocabularies -----------------------------------------------------------------------------------------------
        vocabs = self.rows("vocabularies", "SELECT * FROM vocabularies ORDER BY scope, vocabulary")
        vmembers = defaultdict(list)
        for r in self.rows("vocabulary_members", "SELECT * FROM vocabulary_members ORDER BY vocabulary, dataset, column_name"):
            code = r["dataset"] if r["dataset"] in self.codes else self.code(r["dataset"])
            r["code"] = code
            vmembers[r["vocabulary"]].append(r)
        for r in self.rows("vocabulary_codes", "SELECT * FROM vocabulary_codes ORDER BY vocabulary, code"):
            self.vocab_codes[r["vocabulary"]].append([r["code"], r["label"], r["valid_from"], r["valid_to"]])
        bridges = self.rows("code_bridges")
        vindex = []
        for v in vocabs:
            vid = v["vocabulary"]
            info = {"vocabulary": vid, "label": v.get("label") or vid, "scope": v.get("scope"), "kind": v.get("kind"),
                    "codelist": v.get("codelist"), "system": v.get("system"), "slug": slug(vid)}
            self.vocab_label[vid] = info
            for r in vmembers.get(vid, []):
                if r["code"]:
                    self.by_dataset[r["code"]]["vocab"].setdefault(r["column_name"], [])
                    if all(x["vocabulary"] != vid for x in self.by_dataset[r["code"]]["vocab"][r["column_name"]]):
                        self.by_dataset[r["code"]]["vocab"][r["column_name"]].append(info)
            if v.get("scope") == "column":
                continue  # shown with its column, inline: a page of its own would hold one column
            ms = vmembers.get(vid, [])
            per_ds = defaultdict(list)
            for r in ms:
                per_ds[r["code"] or r["dataset"]].append({k: r.get(k) for k in ("column_name", "codelist", "basis", "role", "first_year", "last_year")})
            entry = {**v, "bridged_from": jl(v.get("bridged_from")) or [], "slug": info["slug"], "label": info["label"],
                     "datasets_list": [{"dataset": k, "dataset_name": dsname.get(k), "resolved": k in self.codes, "columns": c}
                                       for k, c in sorted(per_ds.items(), key=lambda kv: (-len(kv[1]), str(kv[0])))],
                     "bridges": [b for b in bridges if b.get("to_vocabulary") == vid or b.get("from_classification") == vid]}
            write(f"vocabularies/{info['slug']}.json", entry)
            vindex.append({k: v.get(k) for k in ("vocabulary", "scope", "kind", "system", "authority", "codes", "vintages", "members", "datasets")}
                          | {"label": info["label"], "slug": info["slug"], "what": (v.get("what") or "")[:240] or None})
        write("vocabularies.json", vindex)
        out["vocabularies"] = len(vindex)

        # links ----------------------------------------------------------------------------------------------------------
        links = self.rows("links", "SELECT * FROM links ORDER BY name")
        passes = defaultdict(list)
        for r in self.rows("link_passes", "SELECT * FROM link_passes ORDER BY link, pass_order"):
            r["keys"] = jl(r["keys"]) or []
            passes[r["link"]].append(r)
        runs = defaultdict(list)
        for r in self.rows("link_runs", "SELECT * FROM link_runs ORDER BY link, current DESC, file"):
            for k in ("verdict_reasons", "validations", "params", "codes"):
                r[k] = jl(r.get(k))
            runs[r["link"]].append(r)
        lindex = []
        for lk in links:
            left, right = self.code(lk["left_dataset"]), self.code(lk["right_dataset"])
            rs = runs.get(lk["name"], [])
            judged = [r for r in rs if not r.get("selected_nothing")]  # an empty selection is no evidence, not a verdict
            current = [r for r in judged if r.get("current")]
            pool = current or judged
            best = min(pool, key=lambda r: verdict_rank(r.get("verdict")), default=None)
            tally = defaultdict(int)
            for r in pool:
                tally[r.get("verdict") or "no verdict"] += 1
            entry = {**lk, "validations": jl(lk.get("validations")), "compared": jl(lk.get("compared")),
                     **({"parameters": jl(lk.get("parameters"))} if "parameters" in lk else {}),  # newer maps: description is reader text
                     "left": left, "right": right, "left_name": dsname.get(left), "right_name": dsname.get(right),
                     "passes": passes.get(lk["name"], []), "runs": rs, "best": best and best.get("verdict"),
                     "tally": dict(tally), "slug": slug(lk["name"])}
            write(f"links/{entry['slug']}.json", entry)
            summary = {k: entry[k] for k in ("name", "slug", "description", "left", "right", "left_name", "right_name",
                                             "same_event", "best", "tally", "person_left", "person_right")} | {"runs": len(rs), "current_runs": len(current)}
            lindex.append(summary)
            for side in {left, right} - {None}:
                self.by_dataset[side]["links"].append(summary)
        write("links.json", lindex)
        # the verdict's thresholds, when the map carries them (no band is drawn from anywhere else)
        write("verdict_bands.json", self.rows("link_verdict_bands"))
        out["links"] = len(lindex)

        # crosswalks, bridges, geography, open questions -------------------------------------------------------------
        write("crosswalks.json", [{**r, "systems": jl(r.get("systems")), "routes": jl(r.get("routes"))} for r in self.rows("crosswalks")])
        write("bridges.json", bridges)
        write("geography.json", [{**r, "systems": jl(r.get("systems"))} for r in self.rows("geography_levels", "SELECT * FROM geography_levels ORDER BY level")])
        write("open_questions.json", self.rows("open_questions", "SELECT * FROM open_questions ORDER BY scope DESC, status, key"))

        # the route graph -------------------------------------------------------------------------------------------------
        write("graph.json", self.graph(members, vmembers, lindex, dsname))
        return out

    def graph(self, members, vmembers, lindex, dsname) -> dict:
        """Datasets as nodes; edges keep the map's kind: `key` (shared identifier, record level), `link` (a judged record
        linkage, record level unless not viable), `vocabulary` and `place` (shared canonical vocabulary, aggregate level).
        Aggregate edges are stored as groups (a vocabulary and its datasets), not as every pair."""
        keys = defaultdict(lambda: defaultdict(list))
        for r in members:
            if r.get("join_key") and r["code"]:
                keys[r["join_key"]][r["code"]].append({"column": r["column_name"], "grain": r.get("grain"), "as_of": r.get("as_of")})
        what = {k["name"]: k.get("what") for k in self.rows("join_keys")}
        key_groups = [{"key": k, "what": what.get(k), "members": {d: v[0] for d, v in ds.items()}}
                      for k, ds in sorted(keys.items()) if len(ds) > 1]
        link_edges = [{"name": l["name"], "slug": l["slug"], "a": l["left"], "b": l["right"], "verdict": l["best"],
                       "same_event": l["same_event"]} for l in lindex if l["left"] and l["right"]]
        vocab_groups = []
        for vid, info in self.vocab_label.items():
            if info["scope"] != "canonical":
                continue
            ds = sorted({r["code"] for r in vmembers.get(vid, []) if r["code"]})
            if len(ds) > 1:
                vocab_groups.append({"vocabulary": vid, "label": info["label"], "slug": info["slug"],
                                     "kind": "place" if info.get("kind") == "geography" else "vocabulary",
                                     "members": {d: sorted({r["column_name"] for r in vmembers[vid] if r["code"] == d}) for d in ds}})
        nodes = sorted(self.codes)
        return {"nodes": [{"id": d, "name": dsname.get(d)} for d in nodes], "keys": key_groups, "links": link_edges,
                "vocabularies": vocab_groups}
