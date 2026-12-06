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
