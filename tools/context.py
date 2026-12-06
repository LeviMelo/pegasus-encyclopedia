"""The context the map describes beside DATASUS (pegasus_data's fields, products and SIDRA index), and the editions of a
source, as JSON for the site. Read from the map's tables only; the SIDRA index (9,000+ tables) goes under public/ and is
fetched by its page, the rest is rendered at build time."""

from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

from connections import jl

PUBLIC = Path(__file__).resolve().parents[1] / "public" / "context-data"


def build(m, write) -> dict:
    out = {}
    fields = [{**r, "years_held": None, "n_years": len(jl(r.get("years_held")) or [])} for r in m.rows("fields", "SELECT * FROM fields ORDER BY source, name")]
    members = defaultdict(list)
    for r in m.rows("product_members", "SELECT * FROM product_members ORDER BY product, name"):
        members[r["product"]].append({**r, "detail": jl(r.get("detail"))})
    products = [{**r, "stores": jl(r.get("stores")), "members": members.get(r["id"], [])}
                for r in m.rows("products", "SELECT * FROM products ORDER BY kind, id")]
    editions = [{**r, "differs": jl(r.get("differs")) or [], "evidence": jl(r.get("evidence"))} for r in m.rows("editions", "SELECT * FROM editions ORDER BY is_default DESC, edition")]
    write("context.json", {"fields": fields, "products": products, "editions": editions,
                           "not_established": m.rows("joins_not_established")})
    sidra = m.rows("sidra_tables", "SELECT id, name, research, subject, frequency, first_period, last_period, levels, variables, curated FROM sidra_tables ORDER BY id")
    if sidra:
        PUBLIC.mkdir(parents=True, exist_ok=True)
        (PUBLIC / "sidra.json").write_text(json.dumps([[r["id"], r["name"], r["research"], r["subject"], r["frequency"], r["first_period"],
                                                        r["last_period"], jl(r["levels"]) or [], r["variables"], r["curated"]] for r in sidra],
                                                      ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    out.update(fields=len(fields), products=len(products), sidra=len(sidra), editions=len(editions))
    return out
