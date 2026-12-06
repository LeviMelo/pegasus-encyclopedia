// The sky's graph, laid out once at build time: datasets (stars), the subjects they observe (hubs) and the record-level
// joins between datasets. Positions are deterministic (seeded start, ForceAtlas2), so every build draws the same sky.
import Graph from "graphology";
import forceAtlas2 from "graphology-layout-forceatlas2";
import { datasets, subjects, optional } from "./data";

export function skyGraph() {
  const g = new Graph({ type: "undirected", multi: false });
  const ds = datasets();
  const bySys = new Map<string, any[]>();
  for (const d of ds) (bySys.get(d.system) ?? bySys.set(d.system, []).get(d.system)!).push(d);
  let seed = 11;
  const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
  [...bySys.keys()].sort().forEach((sys, i, all) => {
    const a = (i / all.length) * Math.PI * 2;
    for (const d of bySys.get(sys)!) {
      g.addNode(d.code, { kind: "dataset", system: sys, label: d.code, name: d.translated_name ?? d.official_name ?? "",
        x: Math.cos(a) * 100 + rnd() * 20, y: Math.sin(a) * 100 + rnd() * 20, size: 1.5 + Math.log10((d.columns_total ?? 1) + 1) * 0.9 });
    }
    const list = bySys.get(sys)!;
    for (let k = 1; k < list.length; k++) g.mergeEdge(list[k - 1].code, list[k].code, { kind: "system", weight: 2 });
  });
  for (const s of subjects()) {
    if (!s.datasets) continue;
    const id = `subject:${s.subject}`;
    g.addNode(id, { kind: "subject", label: s.subject, slug: s.slug, x: rnd() * 200 - 100, y: rnd() * 200 - 100, size: 3 + Math.sqrt(s.datasets) * 0.75 });
    const sub = optional<any>(`subjects/${s.slug}.json`, null);
    for (const d of sub?.datasets_list ?? []) if (d.states > 0 && g.hasNode(d.dataset)) g.mergeEdge(id, d.dataset, { kind: "observes", weight: 0.6 });
  }
  const graph = optional<any>("graph.json", null);
  if (graph) {
    for (const k of graph.keys) {
      const m = Object.keys(k.members).filter((d) => g.hasNode(d));
      for (let i = 0; i < m.length; i++) for (let j = i + 1; j < m.length; j++) if (!g.hasEdge(m[i], m[j])) g.addEdge(m[i], m[j], { kind: "record", weight: 1 });
    }
    for (const l of graph.links) if (l.verdict && l.verdict !== "not viable" && l.a !== l.b && g.hasNode(l.a) && g.hasNode(l.b) && !g.hasEdge(l.a, l.b)) g.addEdge(l.a, l.b, { kind: "record", weight: 1 });
  }
  forceAtlas2.assign(g, { iterations: 600, settings: { ...forceAtlas2.inferSettings(g), gravity: 1.2, scalingRatio: 6, barnesHutOptimize: false, edgeWeightInfluence: 1 } });
  return g.export();
}
