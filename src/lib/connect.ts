// The connection views (DESIGN.md §3.1), read from the map's declared connections (graph.json, built from the
// map's join keys, judged linkages and canonical vocabularies) and from the personal-identifier flags the map puts on
// columns. Nothing here infers a connection the map does not state.
import { datasets, optional, systems } from "./data";

export type Cell = { column: string; grain?: string | null; as_of?: string | null; personal?: boolean };
export type Row = { id: string; kind: "key" | "personal" | "place"; label: string; what?: string | null; href?: string; cells: Record<string, Cell[]> };

let cache: any = null;

function personalColumns() {
  // dataset -> subject.property -> columns, from the map's personal-identifier flag on each column's subjects
  const out = new Map<string, Map<string, Cell[]>>();
  for (const d of datasets()) {
    const e = optional<any>(`datasets/${d.code}.json`, null);
    for (const c of e?.columns ?? [])
      for (const s of c.subjects ?? []) {
        if (!s.personal) continue;
        const k = `${s.subject} · ${s.property}`;
        const m = out.get(d.code) ?? out.set(d.code, new Map()).get(d.code)!;
        const list = m.get(k) ?? m.set(k, []).get(k)!;
        if (!list.some((x) => x.column === c.name)) list.push({ column: c.name, grain: s.grain, as_of: s.as_of, personal: true });
      }
  }
  return out;
}

export function connections() {
  if (cache) return cache;
  const g = optional<any>("graph.json", null);
  const ds = datasets();
  const sysOf = new Map(ds.map((d) => [d.code, d.system as string]));
  const rows: Row[] = [];
  for (const k of g?.keys ?? [])
    rows.push({ id: `key:${k.key}`, kind: "key", label: k.key, what: k.what, href: `/guide/#key-${k.key}`,
      cells: Object.fromEntries(Object.entries<any>(k.members).map(([d, m]) => [d, [{ column: m.column, grain: m.grain, as_of: m.as_of }]])) });
  const pers = personalColumns();
  const byProp = new Map<string, Record<string, Cell[]>>();
  for (const [d, m] of pers) for (const [k, cells] of m) (byProp.get(k) ?? byProp.set(k, {}).get(k)!)[d] = cells;
  for (const [k, cells] of [...byProp].sort((a, b) => Object.keys(b[1]).length - Object.keys(a[1]).length))
    if (Object.keys(cells).length >= 2) rows.push({ id: `personal:${k}`, kind: "personal", label: k, cells });
  for (const v of (g?.vocabularies ?? []).filter((v: any) => v.kind === "place"))
    rows.push({ id: `place:${v.vocabulary}`, kind: "place", label: v.label, href: `/vocabularies/${v.slug}/`,
      cells: Object.fromEntries(Object.entries<any>(v.members).map(([d, cols]) => [d, (cols as string[]).map((c) => ({ column: c }))])) });

  // systems × systems: the strongest connection between any of their datasets, and every dataset pair behind it
  type Pair = { a: string; b: string; how: { kind: "key" | "link" | "vocabulary" | "place"; name: string; slug?: string; verdict?: string | null }[] };
  const pairs = new Map<string, Pair>();
  const add = (a: string, b: string, h: Pair["how"][number]) => {
    if (a === b || !sysOf.has(a) || !sysOf.has(b)) return;
    const [x, y] = a < b ? [a, b] : [b, a];
    const p = pairs.get(`${x}|${y}`) ?? pairs.set(`${x}|${y}`, { a: x, b: y, how: [] }).get(`${x}|${y}`)!;
    if (!p.how.some((o) => o.kind === h.kind && o.name === h.name)) p.how.push(h);
  };
  for (const k of g?.keys ?? []) { const m = Object.keys(k.members); for (const a of m) for (const b of m) add(a, b, { kind: "key", name: k.key }); }
  for (const l of g?.links ?? []) add(l.a, l.b, { kind: "link", name: l.name, slug: l.slug, verdict: l.verdict });
  // aggregate connections are kept per system pair only (a vocabulary shared by 90 datasets is 4,000 dataset pairs)
  const sysAgg = new Map<string, Set<string>>();
  for (const v of g?.vocabularies ?? []) {
    const ss = [...new Set(Object.keys(v.members).map((d) => sysOf.get(d)).filter(Boolean) as string[])].sort();
    for (let i = 0; i < ss.length; i++) for (let j = i; j < ss.length; j++) {
      const k = `${ss[i]}|${ss[j]}`;
      (sysAgg.get(k) ?? sysAgg.set(k, new Set()).get(k)!).add(v.label);
    }
  }
  const rank = (p: Pair) => (p.how.some((h) => h.kind === "key") ? 3 : p.how.some((h) => h.kind === "link" && h.verdict && !h.verdict.startsWith("not")) ? 2 : p.how.some((h) => h.kind === "link") ? 1 : 0);
  const sysPairs = new Map<string, { level: "key" | "link" | "aggregate" | "none"; pairs: Pair[]; vocab: string[]; best?: Pair }>();
  const sysList = systems().map((s: any) => s.code).filter((s: string) => ds.some((d) => d.system === s));
  for (const a of sysList) for (const b of sysList) {
    if (a > b) continue;
    const ps = [...pairs.values()].filter((p) => { const sa = sysOf.get(p.a)!, sb = sysOf.get(p.b)!; return (sa === a && sb === b) || (sa === b && sb === a); })
      .sort((p, q) => rank(q) - rank(p));
    const vocab = [...(sysAgg.get(`${a}|${b}`) ?? [])];
    const best = ps[0];
    const level = best && rank(best) === 3 ? "key" : best && rank(best) === 2 ? "link" : vocab.length ? "aggregate" : "none";
    sysPairs.set(`${a}|${b}`, { level, pairs: ps, vocab, best });
  }
  cache = { rows, sysOf, sysList, sysPairs, pairs };
  return cache;
}

/** Routes page address for a pair of datasets. */
export const routeHref = (a: string, b: string) => `/routes/?from=${encodeURIComponent(a)}&to=${encodeURIComponent(b)}`;
