// The two interfaces. English at the root, Portuguese under /pt/: every page exists in both (src/pages/[...lang]/).
// Interface text is written in both languages here and in each page (tr); the map's own prose is shown as the map
// holds it (English) and marked so on Portuguese pages (en()), never machine-translated.
import { datasets } from "./data";
export type Lang = "en" | "pt";
let DS: Map<string, any> | null = null;
const BASE = import.meta.env.BASE_URL.replace(/\/$/, "");

/** getStaticPaths for both languages: each path once at the root and once under /pt/. */
export const withLangs = <T extends { params: Record<string, any>; props?: any }>(paths: T[]) =>
  paths.flatMap((p) => [undefined, "pt"].map((lang) => ({ ...p, params: { ...p.params, lang } })));
export const bothLangs = () => withLangs([{ params: {} }]);

export const langOf = (url: URL): Lang => (url.pathname.startsWith(`${BASE}/pt/`) || url.pathname === `${BASE}/pt` ? "pt" : "en");

/** The same page in the other language. */
export function alternate(url: URL): { en: string; pt: string } {
  const rest = url.pathname.startsWith(BASE) ? url.pathname.slice(BASE.length) : url.pathname;
  const plain = rest.replace(/^\/pt(\/|$)/, "/");
  return { en: `${BASE}${plain}`, pt: `${BASE}/pt${plain}` };
}

export function i18n(url: URL) {
  const L = langOf(url);
  const pt = L === "pt";
  return {
    L, pt,
    /** interface text: English, Portuguese */
    tr: (en: string, ptText: string) => (pt ? ptText : en),
    /** a page of this site in the reader's language */
    h: (p: string) => `${BASE}${pt ? "/pt" : ""}${p.startsWith("/") ? p : "/" + p}`,
    /** the site's root, for data files (the same for both languages) */
    root: BASE,
    fmt: (n: number | null | undefined) => (n == null ? "—" : n.toLocaleString(pt ? "pt-BR" : "en-US")),
    /** a dataset's or system's name: the official (Portuguese) name first on Portuguese pages */
    name: (x: any) => (pt ? x?.official_name ?? x?.translated_name : x?.translated_name ?? x?.official_name) ?? x?.code ?? "",
    altName: (x: any) => {
      const a = pt ? x?.translated_name : x?.official_name, b = pt ? x?.official_name : x?.translated_name;
      return a && a !== b ? a : null;
    },
    /** a dataset's name by its code, in the reader's language (the map's own name when the code is not a dataset) */
    dsName: (code: string | null | undefined, fallback?: string | null) => {
      DS ??= new Map(datasets().map((d: any) => [d.code, d]));
      const d = code ? DS.get(code) : null;
      return d ? (pt ? d.official_name ?? d.translated_name : d.translated_name ?? d.official_name) ?? fallback ?? "" : fallback ?? "";
    },
    /** attributes for the map's English prose on a Portuguese page */
    en: (): Record<string, string> => (pt ? { lang: "en", "data-en": "" } : {}),
    /** a count with its noun: n(1, "dataset", "base") → "1 dataset"; plurals by -s unless given */
    n: (k: number | null | undefined, enS: string, ptS: string, enP?: string, ptP?: string) => {
      const one = k === 1, w = pt ? (one ? ptS : ptP ?? ptS + "s") : one ? enS : enP ?? enS + "s";
      return `${k == null ? "—" : k.toLocaleString(pt ? "pt-BR" : "en-US")} ${w}`;
    },
    years: (a: number | null, b: number | null) => (a == null ? (pt ? "anos não declarados" : "years not stated") : a === b ? `${a}` : `${a}–${b}`),
  };
}
