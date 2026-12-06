// Code labels at build time, read from the code lookup's own shards (public/codes-data, exported at publication by
// pegasus_data's readers: tools/export_codes.py). Nothing is relabelled here; absent shards give an empty answer.
import fs from "node:fs";
import path from "node:path";

const D = path.join(process.cwd(), "public", "codes-data");
const read = (rel: string) => { const p = path.join(D, rel); return fs.existsSync(p) ? JSON.parse(fs.readFileSync(p, "utf-8")) : null; };
let listing: any[] | null = null;
const CHUNK = 256;

/** The rows [code, display, label, windows, level] a code has in one vocabulary (by slug, e.g. "icd10"). */
export function codeRows(code: string, slug: string): any[] {
  listing ??= read("vocabularies.json") ?? [];
  const key = code.toUpperCase().slice(0, 2).replace(/[^A-Z0-9]/g, "_").padEnd(2, "_");
  const shard = read(`c/${key}.json`);
  const refs: number[] = shard?.c?.[code.toUpperCase()] ?? [];
  const out: any[] = [];
  for (let i = 0; i < refs.length; i += 2) {
    const [vi, ri] = [refs[i], refs[i + 1]];
    if (listing![vi]?.[0] !== slug) continue;
    const n = Math.floor(ri / CHUNK);
    const row = n === 0 ? read(`v/${slug}.json`)?.rows?.[ri] : read(`r/${slug}/${n}.json`)?.[ri - n * CHUNK];
    if (row) out.push(row);
  }
  return out;
}

/** a vocabulary's own header (label, the columns that carry it…) */
export const vocabHeader = (slug: string) => { const v = read(`v/${slug}.json`); return v ? { ...v, rows: undefined } : null; };

/** ICD-10's categories and groups [code, label, level], from the code lookup's tree (empty when absent) */
export function icdCategories(): [string, string, string][] {
  const t = read("tree/ICD10.json");
  return t ? Object.entries<any>(t).filter(([, [, level]]) => level === "category" || level === "group").map(([code, [label, level]]) => [code, label, level]) : [];
}
