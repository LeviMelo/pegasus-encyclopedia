// The sky's graph, laid out once at build time. Systems are constellations: each system's datasets sit in a small disc
// around the system's place. Systems are placed by how they connect (record-level joins pull hardest, shared subjects
// a little), then the hubs (subjects, and the shared classifications and places) are placed among the systems that
// observe them, with the systems held still. Record-level joins are drawn once per pair of systems; the joins of one
// dataset, and the spokes of one hub, are drawn when the reader points at it. Every position is deterministic.
import Graph from "graphology";
import forceAtlas2 from "graphology-layout-forceatlas2";
import noverlap from "graphology-layout-noverlap";
import { datasets, subjects, optional, systems } from "./data";

const GOLDEN = Math.PI * (3 - Math.sqrt(5));
let seed = 7;
const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);

export function skyGraph() {
  seed = 7;
  const ds = datasets();
  const sysOf = new Map(ds.map((d) => [d.code, d.system as string]));
  const bySys = new Map<string, any[]>();
  for (const d of ds) (bySys.get(d.system) ?? bySys.set(d.system, []).get(d.system)!).push(d);
  const sysName = new Map(systems().map((s: any) => [s.code, s.translated_name ?? s.official_name ?? s.code]));
  const sysPt = new Map(systems().map((s: any) => [s.code, s.official_name ?? s.translated_name ?? s.code]));
  const graph = optional<any>("graph.json", null);

  // record-level pairs of datasets: shared identifiers and judged linkages that are not "not viable"
  const recPairs = new Map<string, { a: string; b: string; how: Set<string> }>();
  const addPair = (a: string, b: string, how: string) => {
    if (a === b || !sysOf.has(a) || !sysOf.has(b)) return;
    const [x, y] = a < b ? [a, b] : [b, a];
    const k = `${x}|${y}`;
    (recPairs.get(k) ?? recPairs.set(k, { a: x, b: y, how: new Set() }).get(k)!).how.add(how);
  };
  for (const k of graph?.keys ?? []) {
    const m = Object.keys(k.members);
    for (let i = 0; i < m.length; i++) for (let j = i + 1; j < m.length; j++) addPair(m[i], m[j], k.key);
  }
  for (const l of graph?.links ?? []) if (l.verdict && l.verdict !== "not viable") addPair(l.a, l.b, l.name);

  // subjects as hubs: those a dataset states something about, in two or more datasets
  const hubs: { id: string; kind: "subject" | "vocabulary"; label: string; slug: string; members: string[]; place?: boolean }[] = [];
  for (const s of subjects()) {
    const sub = optional<any>(`subjects/${s.slug}.json`, null);
    const members = (sub?.datasets_list ?? []).filter((d: any) => d.states > 0 && sysOf.has(d.dataset)).map((d: any) => d.dataset);
    if (members.length >= 2) hubs.push({ id: `subject:${s.subject}`, kind: "subject", label: s.subject, slug: s.slug, members });
  }
  for (const v of graph?.vocabularies ?? [])
    hubs.push({ id: `vocabulary:${v.vocabulary}`, kind: "vocabulary", label: v.label, slug: v.slug, members: Object.keys(v.members).filter((d) => sysOf.has(d)), place: v.kind === "place" });

  // 1. systems, by how they connect
  const L = new Graph({ type: "undirected" });
  const radius = (n: number) => 4 + 2.6 * Math.sqrt(n);
  const sysList = [...bySys.keys()].sort();
  sysList.forEach((s, i) => {
    const a = (i / sysList.length) * Math.PI * 2;
    L.addNode(s, { x: Math.cos(a) * 60, y: Math.sin(a) * 60, size: radius(bySys.get(s)!.length) });
  });
  const bump = (a: string, b: string, w: number) => {
    if (a === b) return;
    if (L.hasEdge(a, b)) L.updateEdgeAttribute(a, b, "weight", (x) => (x ?? 0) + w);
    else L.addEdge(a, b, { weight: w });
  };
  const sysPairs = new Map<string, number>();
  for (const p of recPairs.values()) {
    const [x, y] = [sysOf.get(p.a)!, sysOf.get(p.b)!].sort();
    if (x === y) continue;
    bump(x, y, 1);
    sysPairs.set(`${x}|${y}`, (sysPairs.get(`${x}|${y}`) ?? 0) + 1);
  }
  for (const h of hubs.filter((h) => h.kind === "subject")) {
    const ss = [...new Set(h.members.map((d) => sysOf.get(d)!))].sort();
    for (let i = 0; i < ss.length; i++) for (let j = i + 1; j < ss.length; j++) bump(ss[i], ss[j], 0.15);
  }
  const fa = { ...forceAtlas2.inferSettings(L), adjustSizes: true, gravity: 0.25, scalingRatio: 40, edgeWeightInfluence: 0.5, barnesHutOptimize: false };
  forceAtlas2.assign(L, { iterations: 900, settings: fa });

  // the force layout decides only the order around a ring, so that connected systems sit side by side; each system
  // then takes an arc as wide as its disc, and the ring is as large as the discs need
  const cx = L.reduceNodes((t, _, a) => t + a.x, 0) / L.order, cy = L.reduceNodes((t, _, a) => t + a.y, 0) / L.order;
  const order = [...sysList].sort((p, q) => Math.atan2(L.getNodeAttribute(p, "y") - cy, L.getNodeAttribute(p, "x") - cx)
                                       - Math.atan2(L.getNodeAttribute(q, "y") - cy, L.getNodeAttribute(q, "x") - cx));
  const gap = 5;
  const arcs = order.map((s) => 2 * radius(bySys.get(s)!.length) + gap);
  const R = arcs.reduce((t, x) => t + x, 0) / (2 * Math.PI);
  let run = 0;
  order.forEach((s, i) => {
    const th = ((run + arcs[i] / 2) / R) - Math.PI / 2;
    run += arcs[i];
    L.mergeNodeAttributes(s, { x: Math.cos(th) * R, y: Math.sin(th) * R });
  });
  // 2. hubs inside the ring, at the centre of the systems that observe them (weighted by datasets), drawn a little
  // towards the middle so a hub shared by everyone sits at the heart; then nothing overlapping
  for (const h of hubs) {
    const w = new Map<string, number>();
    for (const d of h.members) w.set(sysOf.get(d)!, (w.get(sysOf.get(d)!) ?? 0) + 1);
    let x = 0, y = 0, t = 0;
    for (const [s, n] of w) { x += L.getNodeAttribute(s, "x") * n; y += L.getNodeAttribute(s, "y") * n; t += n; }
    L.addNode(h.id, { x: (x / t) * 0.72 + (rnd() - 0.5), y: (y / t) * 0.72 + (rnd() - 0.5), size: 5 });
  }
  noverlap.assign(L, { maxIterations: 800, settings: { margin: 4, ratio: 1.1, expansion: 1.05, gridSize: 40 } });

  // 3. the drawn graph
  const g = new Graph({ type: "undirected", multi: true });
  for (const s of sysList) {
    const { x, y } = L.getNodeAttributes(s);
    const list = bySys.get(s)!;
    g.addNode(`system:${s}`, { kind: "system", label: s, name: sysName.get(s), pt: sysPt.get(s), x, y, size: 0.5 });
    // the constellation's name, outside its disc along the ring's radius, aligned away from the centre
    const th = Math.atan2(y, x), out = radius(list.length) + 1.5, c = Math.cos(th);
    g.addNode(`name:${s}`, { kind: "sysname", label: s, name: sysName.get(s), pt: sysPt.get(s), x: x + c * out, y: y + Math.sin(th) * out, size: 0.1,
      align: c > 0.35 ? "left" : c < -0.35 ? "right" : "center" });
    const step = radius(list.length) / Math.sqrt(list.length + 0.5);
    [...list].sort((a, b) => (b.columns_total ?? 0) - (a.columns_total ?? 0)).forEach((d, i) => {
      const r = step * Math.sqrt(i + 0.5), a = i * GOLDEN;
      g.addNode(d.code, { kind: "dataset", system: s, label: d.code, name: d.translated_name ?? d.official_name ?? "", pt: d.official_name ?? d.translated_name ?? "",
        x: x + Math.cos(a) * r, y: y + Math.sin(a) * r, size: 1.6 + Math.log10((d.columns_total ?? 1) + 1) * 0.9 });
    });
  }
  for (const h of hubs) {
    const { x, y } = L.getNodeAttributes(h.id);
    g.addNode(h.id, { kind: h.kind, place: !!h.place, label: h.label, slug: h.slug, datasets: h.members.length, x, y,
      size: (h.kind === "subject" ? 2.6 : 2.2) + Math.sqrt(h.members.length) * 0.55 });
    for (const d of h.members) g.addEdge(h.id, d, { kind: h.kind === "subject" ? "observes" : "uses" });
  }
  for (const p of recPairs.values()) g.addEdge(p.a, p.b, { kind: "record", how: [...p.how].join(", ") });
  for (const [k, n] of sysPairs) {
    const [x, y] = k.split("|");
    g.addEdge(`system:${x}`, `system:${y}`, { kind: "systems", pairs: n });
  }
  return g.export();
}
