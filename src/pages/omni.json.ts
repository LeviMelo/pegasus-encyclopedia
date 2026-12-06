// The omnibox's index: every dataset, system, column name, subject, vocabulary, linkage and ICD-10 category, as
// [kind, key, label, path]. Built once with the site; the omnibox fetches it on first focus.
import fs from "node:fs";
import path from "node:path";
import { datasets, systems, variables, subjects, vocabularies, links } from "../lib/data";
import { TOPICS } from "../lib/topics";

export function GET() {
  const rows: (string | number)[][] = [];
  // a topic: [t, English name, English intro, path, Portuguese name, Portuguese intro]
  for (const t of TOPICS) rows.push(["t", t.en, t.enIntro, `/topics/${t.slug}/`, t.pt, t.ptIntro]);
  for (const d of datasets()) rows.push(["d", d.code, d.translated_name ?? "", `/datasets/${d.code}/`, d.official_name ?? ""]);
  for (const s of systems()) rows.push(["s", s.code, s.translated_name ?? "", `/systems/${s.code}/`, s.official_name ?? ""]);
  for (const v of variables()) rows.push(["c", v.name, v.title ?? "", `/variables/${v.slug}/`, v.datasets]);
  for (const s of subjects()) rows.push(["u", s.subject, s.what ?? "", `/subjects/${s.slug}/`, s.datasets]);
  for (const v of vocabularies()) rows.push(["v", v.vocabulary, v.label ?? "", `/vocabularies/${v.slug}/`, v.datasets ?? 0]);
  for (const l of links()) rows.push(["l", l.name, `${l.left ?? ""} → ${l.right ?? ""}`, `/links/${l.slug}/`, ""]);
  const tree = path.join(process.cwd(), "public", "codes-data", "tree", "ICD10.json");
  if (fs.existsSync(tree)) {
    const t = JSON.parse(fs.readFileSync(tree, "utf-8"));
    for (const [code, [label, level]] of Object.entries<any>(t))
      if (level === "category" || level === "group") rows.push(["i", code, label, `/codes/?q=${encodeURIComponent(code)}`, level === "group" ? 1 : 0]);
  }
  return new Response(JSON.stringify(rows), { headers: { "Content-Type": "application/json" } });
}
