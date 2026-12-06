// The evidence ladder: where a column's meaning comes from, strongest first (DESIGN §1, §5).
export const LADDER = [
  { key: "layout_doc", label: "Layout document", long: "an official layout document published with the data" },
  { key: "def", label: "DEF file", long: "the publisher's own .DEF tabulation file" },
  { key: "manual", label: "Curated", long: "curated by hand from the publisher's documents" },
  { key: "web", label: "Web dictionary", long: "the publisher's web data dictionary" },
  { key: "inferred", label: "Inferred", long: "inferred from the values and context, checked against documents" },
  { key: "undocumented", label: "Undocumented", long: "no document defines it; nothing is asserted" },
] as const;
export const rung = (key: string | null | undefined) =>
  LADDER.find((r) => r.key === key) ?? LADDER[LADDER.length - 1];
