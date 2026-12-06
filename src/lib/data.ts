// Reads the JSON that tools/build_data.py wrote from the edition's map. Build time only.
import fs from "node:fs";
import path from "node:path";

const ROOT = path.join(process.cwd(), "src", "data", "generated");
const cache = new Map<string, unknown>();

export function load<T = any>(rel: string): T {
  if (!cache.has(rel)) cache.set(rel, JSON.parse(fs.readFileSync(path.join(ROOT, rel), "utf-8")));
  return cache.get(rel) as T;
}
export function loadFresh<T = any>(rel: string): T {
  return JSON.parse(fs.readFileSync(path.join(ROOT, rel), "utf-8"));
}

export const edition = () => load("edition.json");
export const systems = () => load<any[]>("systems.json");
export const datasets = () => load<any[]>("datasets.json");
export const variables = () => load<any[]>("variables.json");
export const editions = () => load<any[]>("editions.json");
export const missing = (table: string) => (edition().missing as string[]).includes(table);

const BASE = import.meta.env.BASE_URL.replace(/\/$/, "");
export const u = (p: string) => `${BASE}${p.startsWith("/") ? p : "/" + p}`;

export const fmt = (n: number | null | undefined) => (n == null ? "—" : n.toLocaleString("en-US"));
export const years = (a: number | null, b: number | null) =>
  a == null ? "years not stated" : a === b ? `${a}` : `${a}–${b}`;

// connections layer (phase 2): empty when the edition's map predates it
import fsx from "node:fs";
const exists = (rel: string) => fsx.existsSync(path.join(ROOT, rel));
export const connected = () => Boolean(edition().counts?.connections?.present);
export const subjects = () => (exists("subjects.json") ? load<any[]>("subjects.json") : []);
export const vocabularies = () => (exists("vocabularies.json") ? load<any[]>("vocabularies.json") : []);
export const links = () => (exists("links.json") ? load<any[]>("links.json") : []);
export const optional = <T = any>(rel: string, fallback: T): T => (exists(rel) ? load<T>(rel) : fallback);
export const KIND_LABEL: Record<string, string> = {
  person: "People", event: "Events", institution: "Institutions", place: "Places", thing: "Things", aggregate: "Aggregates",
};
export const KIND_LABEL_PT: Record<string, string> = {
  person: "Pessoas", event: "Eventos", institution: "Instituições", place: "Lugares", thing: "Coisas", aggregate: "Agregados",
};
export const kindLabel = (k: string, pt: boolean) => (pt ? KIND_LABEL_PT : KIND_LABEL)[k] ?? k;
export const VERDICT: Record<string, { label: string; pt: string; tone: string }> = {
  viable: { label: "Viable", pt: "Viável", tone: "good" },
  "use with caution": { label: "Use with caution", pt: "Usar com cautela", tone: "caution" },
  stratified: { label: "Depends on the stratum", pt: "Depende do estrato", tone: "caution" },
  "not viable": { label: "Not viable", pt: "Inviável", tone: "bad" },
};
/** a verdict's label and tone; `pt` gives the Portuguese label (an unknown verdict is shown as the map words it) */
export const verdictOf = (v: string | null | undefined, pt = false) => {
  if (!v) return null;
  const x = VERDICT[v] ?? (v.startsWith("stratified") ? VERDICT.stratified : null);
  return x ? { label: pt ? x.pt : x.label, tone: x.tone } : { label: v, tone: "none" };
};

/** The map's prose uses **bold** and `code`; rendered as HTML, everything else escaped. */
export function md(s: string | null | undefined): string {
  const esc = String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]!);
  return esc.replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>").replace(/`([^`]+)`/g, '<code>$1</code>');
}

/** A readable title for a linkage from its identifier (systems in capitals, words spaced): sih_admissions_to_sim →
 *  "SIH admissions to SIM". The identifier itself is shown beside it in mono. */
const SYS_TOKENS = new Set(["sih", "sim", "sia", "ciha", "sinasc", "sinan", "cnes", "toxc", "toxg", "apac", "aih", "sus"]);
export function linkTitle(name: string): string {
  const w = name.split("_").map((t) => (SYS_TOKENS.has(t) ? t.toUpperCase() : t));
  const s = w.join(" ");
  return s.charAt(0).toUpperCase() + s.slice(1);
}
