// The ranking behind the omnibox and the search page's best matches: one index (omni.json), one ranking.
export type Row = [string, string, string, string, string | number];
export const PT = typeof document !== "undefined" && document.documentElement.lang === "pt-BR";
export const KIND: Record<string, [string, string]> = {
  code: ["Code", "Código"], t: ["Topic", "Tema"], d: ["Dataset", "Base"], s: ["System", "Sistema"], c: ["Column", "Coluna"], u: ["Subject", "Entidade"],
  v: ["Vocabulary", "Vocabulário"], l: ["Linkage", "Vinculação"], i: ["ICD-10", "CID-10"], text: ["Full text", "Texto"],
};
const ORDER: Record<string, number> = { t: -1, d: 0, s: 1, c: 2, i: 3, u: 4, v: 5, l: 6 };
export const fold = (s: string) => s.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase();
export const esc = (s: string) => s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]!);
let rows: (Row & { f?: string })[] | null = null;
let loading: Promise<void> | null = null;
export const loaded = () => rows !== null;

export function load(rootPath: string) {
  loading ??= fetch(`${rootPath}/omni.json`).then((r) => r.json()).then((d: Row[]) => {
    rows = d.map((r) => Object.assign(r, { f: fold(`${r[1]} ${r[2]} ${r[0] === "d" || r[0] === "s" || r[0] === "t" ? `${r[4]} ${(r as any)[5] ?? ""}` : ""}`) }));
  });
  return loading;
}

/** the best hits for the words, and the top score (95 and above: an exact code or name) */
export function rank(q: string, limit = 9): { hits: Row[]; top: number; kinds: Set<string> } {
  const qf = fold(q.trim()), qk = qf.replace(/[.\s-]/g, "");
  if (!qf || !rows) return { hits: [], top: 0, kinds: new Set() };
  const words = qf.split(/\s+/).filter(Boolean);
  const out: { r: Row; s: number }[] = [];
  for (const r of rows) {
    const key = fold(r[0] === "t" && PT ? String(r[4]) : r[1]), keyk = key.replace(/[.\s-]/g, "");
    let s = -1;
    // a dataset, system or topic is also found by its name: a name equal to the words outranks a column of that name
    const names = r[0] === "d" || r[0] === "s" || r[0] === "t" ? [fold(String(r[2] ?? "")), fold(String(r[4] ?? ""))].filter(Boolean) : [];
    if (key === qf || keyk === qk) s = r[0] === "c" || r[0] === "u" ? 85 : 100;
    else if (names.some((n) => n === qf)) s = 96;
    else if (names.some((n) => n.startsWith(qf + " ") || n.startsWith(qf + ","))) s = 80;
    else if (key.startsWith(qf) || (qk.length > 1 && keyk.startsWith(qk))) s = 70 - Math.min(20, key.length - qf.length);
    else if (words.every((w) => (r as any).f.includes(w))) s = 30 + (words.some((w) => new RegExp(`\\b${w.replace(/[^a-z0-9]/g, "")}`).test((r as any).f)) ? 10 : 0);
    if (s < 0) continue;
    if (r[0] === "c" || r[0] === "u" || r[0] === "v") s += Math.min(8, Math.log2(1 + Number(r[4] || 0)));
    if (r[0] === "i" && r[4] === 1) s -= 2;
    out.push({ r, s: s - ORDER[r[0]] * 0.5 });
  }
  out.sort((a, b) => b.s - a.s);
  return { hits: out.slice(0, limit).map((x) => x.r), top: out[0]?.s ?? 0, kinds: new Set(out.map((x) => x.r[0])) };
}

/** a hit's label (its name or description in the page's language) and its key */
export const labelOf = (r: Row) => (r[0] === "t" ? (PT ? (r as any)[5] : r[2]) : r[0] === "d" || r[0] === "s" ? (PT ? (r[4] as string) || r[2] : r[2] || (r[4] as string)) : r[2]);
export const keyOf = (r: Row) => (r[0] === "t" && PT ? String(r[4]) : r[1]);
