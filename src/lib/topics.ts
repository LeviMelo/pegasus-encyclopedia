// Topics (DESIGN.md §11.3): what researchers study, each grouping the map's subjects and the systems whose datasets are
// about it. This is a PRESENTATION mapping kept by the site for browsing; it adds no meaning. A dataset's place under a
// topic follows from the map: it belongs to one of the topic's systems, or one of its columns has a core subject.
import { datasets, optional, subjects } from "./data";

export type Topic = {
  slug: string; en: string; pt: string;
  enIntro: string; ptIntro: string;
  systems: string[]; subjects: string[]; core: string[];
  byDisease?: boolean;
};

export const TOPICS: Topic[] = [
  { slug: "deaths", en: "Deaths", pt: "Óbitos", systems: ["SIM"], subjects: ["death", "deceased", "certifier"], core: ["death", "deceased"],
    enIntro: "Death certificates and the other datasets that record a death: causes, place, date and who died.",
    ptIntro: "Declarações de óbito e as demais bases que registram um óbito: causas, local, data e quem morreu." },
  { slug: "births", en: "Births and pregnancy", pt: "Nascimentos e gestação", systems: ["SINASC", "SISPRENATAL"],
    subjects: ["birth", "baby", "pregnancy", "mother", "father", "informant", "family"], core: ["birth", "baby", "pregnancy"],
    enIntro: "Live-birth declarations, prenatal care, and every dataset that records a pregnancy or a birth.",
    ptIntro: "Declarações de nascido vivo, pré-natal e todas as bases que registram uma gestação ou um nascimento." },
  { slug: "hospital-admissions", en: "Hospital admissions", pt: "Internações hospitalares", systems: ["SIH", "CIH", "CIHA"],
    subjects: ["admission", "act", "patient", "maintainer"], core: ["admission"],
    enIntro: "Hospital stays paid by SUS (SIH), stays not paid by SUS (CIH, CIHA), and other datasets that record an admission.",
    ptIntro: "Internações pagas pelo SUS (SIH), internações não pagas pelo SUS (CIH, CIHA) e outras bases que registram uma internação." },
  { slug: "outpatient-care", en: "Outpatient care", pt: "Atendimento ambulatorial", systems: ["SIA"],
    subjects: ["procedure", "authorisation", "care", "treatment", "patient"], core: ["procedure", "authorisation", "care"],
    enIntro: "Outpatient procedures paid by SUS: everyday production, and the authorised high-complexity treatments (APAC) such as chemotherapy, radiotherapy and dialysis.",
    ptIntro: "Procedimentos ambulatoriais pagos pelo SUS: a produção do dia a dia e os tratamentos de alta complexidade autorizados (APAC), como quimioterapia, radioterapia e diálise." },
  { slug: "notifiable-diseases", en: "Notifiable diseases", pt: "Doenças de notificação", byDisease: true,
    systems: ["SINAN", "ESUSNOTIFICA", "RESP", "SRAG", "FA", "PCE"], subjects: ["case", "notification", "outbreak", "epizootic", "perpetrator", "survey"], core: ["case", "notification"],
    enIntro: "Diseases and injuries that must be reported to the health authorities, one dataset per disease: dengue, tuberculosis, syphilis, violence and the rest.",
    ptIntro: "Doenças e agravos de notificação compulsória, uma base por agravo: dengue, tuberculose, sífilis, violência e os demais." },
  { slug: "cancer", en: "Cancer screening and treatment", pt: "Rastreamento e tratamento do câncer", systems: ["SISCAN", "PAINEL_ONCOLOGIA"],
    subjects: ["exam"], core: ["exam"],
    enIntro: "Cervical and breast cancer screening exams and their results, and the time from a cancer diagnosis to the first treatment.",
    ptIntro: "Exames de rastreamento do câncer do colo do útero e de mama e seus resultados, e o tempo do diagnóstico de câncer ao primeiro tratamento." },
  { slug: "facilities", en: "Health facilities", pt: "Estabelecimentos de saúde", systems: ["CNES"],
    subjects: ["facility", "establishment", "team", "bed", "equipment", "service", "habilitation"], core: ["establishment"],
    enIntro: "The national register of hospitals, clinics and laboratories (CNES): their beds, equipment, teams and services, month by month.",
    ptIntro: "O cadastro nacional de hospitais, clínicas e laboratórios (CNES): leitos, equipamentos, equipes e serviços, mês a mês." },
  { slug: "professionals", en: "Health professionals", pt: "Profissionais de saúde", systems: [],
    subjects: ["professional", "prescriber"], core: ["professional", "prescriber"],
    enIntro: "Health professionals as the facility register lists them and as billed acts and prescriptions name them.",
    ptIntro: "Profissionais de saúde como o cadastro de estabelecimentos os lista e como atos cobrados e receitas os nomeiam." },
  { slug: "medicines", en: "Medicines and supplies", pt: "Medicamentos e insumos", systems: ["SNGPC", "BNAFAR", "SIES"],
    subjects: ["medicine", "prescription", "sale", "stock", "distribution"], core: ["medicine", "stock", "distribution"],
    enIntro: "Pharmacy sales of controlled medicines, medicine stocks held by facilities, and the distribution of strategic supplies.",
    ptIntro: "Vendas de medicamentos controlados em farmácias, estoques de medicamentos dos estabelecimentos e a distribuição de insumos estratégicos." },
  { slug: "vaccination", en: "Vaccination", pt: "Vacinação", systems: ["PNI", "DADOS_ABERTOS"],
    subjects: ["dose", "vaccination"], core: ["dose", "vaccination"],
    enIntro: "Vaccine doses applied and vaccination coverage, by place, vaccine and period.",
    ptIntro: "Doses de vacina aplicadas e cobertura vacinal, por lugar, vacina e período." },
  { slug: "population", en: "Population", pt: "População", systems: ["IBGE", "CENSO2010", "TSE"],
    subjects: ["population", "person", "household", "emigrant"], core: ["population"],
    enIntro: "Population counts, estimates and projections, census microdata and indicators: the denominators that rates need.",
    ptIntro: "Contagens, estimativas e projeções de população, microdados do censo e indicadores: os denominadores de que as taxas precisam." },
  { slug: "places", en: "Places and environment", pt: "Lugares e ambiente", systems: ["REGIAO", "S2ID", "SISAGUA", "SENATRAN", "INEP"],
    subjects: ["municipality", "disaster", "supply", "institution", "sample", "analysis", "monitoring", "tanker", "school"], core: [],
    enIntro: "Municipalities and health regions, drinking-water quality, disasters, vehicle fleets and schools: what surrounds the health records.",
    ptIntro: "Municípios e regiões de saúde, qualidade da água, desastres, frota de veículos e escolas: o que cerca os registros de saúde." },
  { slug: "health-plans", en: "Private health plans", pt: "Planos de saúde privados", systems: ["ANS"],
    subjects: ["beneficiary", "beneficiaries", "plan", "operator"], core: ["beneficiary", "beneficiaries"],
    enIntro: "Beneficiaries of private health plans, the plans and their operators, and the care they bill.",
    ptIntro: "Beneficiários de planos de saúde privados, os planos e suas operadoras, e o atendimento que faturam." },
  { slug: "money", en: "Health spending and transfers", pt: "Gastos e repasses em saúde", systems: ["SIOPS", "FNS", "SICONFI", "CGU"],
    subjects: ["declaration"], core: ["declaration"],
    enIntro: "What municipalities and states declare they spend on health, and the federal transfers that pay for it.",
    ptIntro: "O que municípios e estados declaram gastar em saúde e os repasses federais que pagam por isso." },
  { slug: "indicators", en: "Indicators and tabulation tools", pt: "Indicadores e ferramentas de tabulação", systems: ["MGDI", "TABNET", "TABWIN", "TABDOS"],
    subjects: [], core: [],
    enIntro: "The Ministry of Health's registry of the indicators it monitors, and DATASUS's tabulation programs (software, not data).",
    ptIntro: "O registro de indicadores que o Ministério da Saúde monitora e os programas de tabulação do DATASUS (software, não dados)." },
];

export type TopicDataset = { d: any; main: boolean; via: string[] };

let SUBS: Map<string, string[]> | null = null;
/** each dataset's subjects, from its entry in the map */
export function subjectsOf(code: string): string[] {
  SUBS ??= new Map(datasets().map((d: any) => [d.code, optional<any>(`datasets/${d.code}.json`, null)?.connections?.subjects ?? []]));
  return SUBS.get(code) ?? [];
}

/** The datasets under a topic: those of its systems first, then those of other systems with a column about a core subject. */
export function topicDatasets(t: Topic): TopicDataset[] {
  const out: TopicDataset[] = [];
  for (const d of datasets()) {
    const subs = subjectsOf(d.code);
    const via = t.core.filter((s) => subs.includes(s));
    if (t.systems.includes(d.system)) out.push({ d, main: true, via });
    else if (via.length) out.push({ d, main: false, via });
  }
  return out.sort((a, b) => Number(b.main) - Number(a.main) || t.systems.indexOf(a.d.system) - t.systems.indexOf(b.d.system) || a.d.code.localeCompare(b.d.code));
}

/** the topics a dataset is listed under */
export function topicsOf(d: any): Topic[] {
  const subs = subjectsOf(d.code);
  return TOPICS.filter((t) => t.systems.includes(d.system) || t.core.some((s) => subs.includes(s)));
}

/** subjects of the map that no topic lists: reported at build so the mapping stays whole */
export function unplacedSubjects(): string[] {
  const placed = new Set(TOPICS.flatMap((t) => t.subjects));
  return subjects().map((s: any) => s.subject).filter((s: string) => !placed.has(s));
}
