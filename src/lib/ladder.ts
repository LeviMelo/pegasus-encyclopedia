// The evidence ladder: where a column's meaning comes from, strongest first (DESIGN §1, §5).
export const LADDER = [
  { key: "layout_doc", label: "Layout document", long: "an official layout document published with the data",
    pt: "Documento de layout", ptLong: "um documento oficial de layout publicado com os dados" },
  { key: "def", label: "DEF file", long: "the publisher's own .DEF tabulation file",
    pt: "Arquivo DEF", ptLong: "o próprio arquivo de tabulação .DEF do publicador" },
  { key: "manual", label: "Curated", long: "curated by hand from the publisher's documents",
    pt: "Curado", ptLong: "curado à mão a partir dos documentos do publicador" },
  { key: "web", label: "Web dictionary", long: "the publisher's web data dictionary",
    pt: "Dicionário web", ptLong: "o dicionário de dados na web do publicador" },
  { key: "inferred", label: "Inferred", long: "inferred from the values and context, checked against documents",
    pt: "Inferido", ptLong: "inferido dos valores e do contexto, conferido com documentos" },
  { key: "undocumented", label: "Undocumented", long: "no document defines it; nothing is asserted",
    pt: "Não documentado", ptLong: "nenhum documento o define; nada é afirmado" },
] as const;
export const rung = (key: string | null | undefined) =>
  LADDER.find((r) => r.key === key) ?? LADDER[LADDER.length - 1];
/** a rung's short and long label in the reader's language */
export const rungText = (key: string | null | undefined, pt: boolean) => {
  const r = rung(key);
  return pt ? { label: r.pt, long: r.ptLong } : { label: r.label, long: r.long };
};
