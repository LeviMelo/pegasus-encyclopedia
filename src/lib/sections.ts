// The site's sections (DESIGN.md §11.3): plain nouns that name their destination. Each section's label is the title of
// its landing page; each page in a section has the label it is listed under as its own title. Breadcrumbs follow
// from here: Home › section › page › (the entry).
export type Page = { key: string; en: string; pt: string; href: string };
export type Section = Page & { pages: Page[] };

export const SECTIONS: Section[] = [
  { key: "datasets", en: "Datasets", pt: "Bases de dados", href: "/datasets/", pages: [
    { key: "systems", en: "Systems", pt: "Sistemas", href: "/systems/" },
    { key: "context", en: "Context data", pt: "Dados de contexto", href: "/context/" },
  ] },
  { key: "topics", en: "Topics", pt: "Temas", href: "/topics/", pages: [
    { key: "subjects", en: "Subjects", pt: "Entidades", href: "/subjects/" },
  ] },
  { key: "lookup", en: "Codes and columns", pt: "Códigos e colunas", href: "/lookup/", pages: [
    { key: "codes", en: "Find a code", pt: "Buscar um código", href: "/codes/" },
    { key: "variables", en: "Columns", pt: "Colunas", href: "/variables/" },
    { key: "vocabularies", en: "Vocabularies", pt: "Vocabulários", href: "/vocabularies/" },
    { key: "search", en: "Search", pt: "Busca", href: "/search/" },
  ] },
  { key: "combine", en: "Combining datasets", pt: "Combinar bases", href: "/combine/", pages: [
    { key: "routes", en: "Route between two datasets", pt: "Rota entre duas bases", href: "/routes/" },
    { key: "links", en: "Record linkages", pt: "Vinculações de registros", href: "/links/" },
    { key: "connect", en: "Join matrix", pt: "Matriz de ligação", href: "/connect/" },
    { key: "crosswalks", en: "Crosswalks and code bridges", pt: "Tabelas de equivalência e pontes de códigos", href: "/crosswalks/" },
  ] },
  { key: "guide", en: "Guide", pt: "Guia", href: "/guide/", pages: [
    { key: "tour", en: "Tour: one question from start to finish", pt: "Roteiro: uma pergunta do começo ao fim", href: "/tour/" },
    { key: "glossary", en: "Glossary", pt: "Glossário", href: "/guide/glossary/" },
    { key: "questions", en: "Open and settled questions", pt: "Questões em aberto e resolvidas", href: "/questions/" },
  ] },
  { key: "about", en: "About", pt: "Sobre", href: "/about/", pages: [
    { key: "editions", en: "Editions", pt: "Edições", href: "/editions/" },
  ] },
];

/** The section a page belongs to, and the page itself (null when the page is the section's landing). */
export function locate(nav: string | undefined): { section: Section; page: Page | null } | null {
  if (!nav) return null;
  for (const s of SECTIONS) {
    if (s.key === nav) return { section: s, page: null };
    const p = s.pages.find((x) => x.key === nav);
    if (p) return { section: s, page: p };
  }
  return null;
}
