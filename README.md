# VIGIA-AI — Open Architecture for Continuous Public-Budget Oversight by Artificial Intelligence

*VIGIA-AI — Arquitetura Aberta de Fiscalização Orçamentária Contínua por Inteligência Artificial*
*VIGIA-AI — Arquitectura Abierta de Fiscalización Presupuestaria Continua mediante Inteligencia Artificial*

> **Open note:** The ideas, architecture and methods in this repository are published for public debate and free implementation. **Any country, government, public body or regulator, institution or company may apply and implement them — in whole or in part, as applicable to its competence and legal order — adapting them to its own reality, without any need for authorization.**

**VIGIA-AI** (*Verificação Inteligente de Gastos e Integridade Administrativa* — Intelligent Verification of Spending and Administrative Integrity) is an open-source architecture and working detector engine for continuous auditing of public spending. It combines deterministic rules derived directly from legislation (*Compliance as Code*) with robust statistics, AI and graph analysis, in two modes: an **integrated preventive mode** (blocking irregular commitments before settlement) and a **distributed citizen mode** (free software that runs on an ordinary computer so any citizen can audit public data and produce reproducible evidence).

## The problem

Oversight of public money is still mostly manual, sampling-based and *ex post* — after the damage. That asymmetry sustains three pathologies: (1) circumvention of the constitutional pay ceiling (Art. 37, XI, CF/88) through items disguised as indemnities — the *penduricalhos*; (2) diversion of earmarked funds (school meals/PNAE, health/SUS, basic education/FUNDEB) to unrelated purchases; and (3) procurement fraud — overpricing, simulated quotes, steered tender notices, expense splitting and cartels run through shell companies.

## The 4-layer hybrid (neuro-symbolic) architecture

| Layer | Function |
|---|---|
| **1 — Open ETL** | Continuous collection from official sources (PNCP, Transparency Portal, SIAFI, SICONFI, Official Gazettes, CNJ pay panel, NF-e, QSA), OCR of scanned PDFs into Apache Parquet tables. |
| **2 — Deterministic Normative Engine** | *Compliance as Code*: consolidated ceiling per taxpayer ID, budget-line × NCM/CATMAT/CNAE compatibility lock, expense-splitting aggregation vs. Art. 75 of Law 14,133/2021. |
| **3 — AI & Anti-Fraud Statistics Engine** | Semantic price standardisation (embeddings), Robust Z-Score, graph analysis/GNNs for cartels and shell companies, Benford forensics, LLM tender-notice auditor. |
| **4 — Immutability, Explainability, Action** | SHA-256 / Merkle-tree evidence trails; precautionary blocking in preventive mode; risk dashboards and draft representations in citizen mode. |

## Fraud vectors (summary)

| Vector | Main detection method |
|---|---|
| Ceiling breach / disguised perks | Consolidation per CPF + Indemnity Denaturation Index — IDI = f_t × u_c × min(1, r_s/0.20); flags at f_t ≥ 0.75 and u_c ≥ 0.80 |
| Diversion of earmarked funds | Deterministic budget-line × NCM/CNAE matrix + NLP classifier |
| Overpricing / overbilling | CATMAT embeddings + Robust Z-Score: Z = 0.6745 × (P − median) / MAD; alert > 2.5, critical > 3.5 |
| Cartel / shell company | Heterogeneous graphs (QSA, addresses, bids) + GNNs |
| Expense splitting | Deterministic aggregation per sub-element and management unit vs. Art. 75 limits |
| Steered tender notice | LLM auditor + RAG over TCU case law and Law 14,133/2021 |
| Single-brand tender specification | Deterministic brand-restriction checker (brand + exclusivity marker, no equivalence clause) — blocked preventively at publication on the central platform (Paper §4.6) |

Full detail: [docs/paper.md](docs/paper.md) · [Manifesto](MANIFESTO.md)

## Read in your language

| Language | Paper | Manifesto | README |
|---|---|---|---|
| English | [docs/paper.md](docs/paper.md) | [MANIFESTO.md](MANIFESTO.md) | this file |
| Português | [docs/paper.pt-BR.md](docs/paper.pt-BR.md) | [MANIFESTO.pt-BR.md](MANIFESTO.pt-BR.md) | [README.pt-BR.md](README.pt-BR.md) |
| Español | [docs/paper.es.md](docs/paper.es.md) | [MANIFESTO.es.md](MANIFESTO.es.md) | [README.es.md](README.es.md) |

Website (GitHub Pages): `pt/`, `en/` and `es/` in this repository.

## Run the MVP detectors

The Phase 1 deterministic engine is implemented in pure Python (standard library only) under `src/vigia_ai/`, with a CLI that emits a reproducible JSON report (SHA-256 of the input file, code version, parameters):

```bash
pip install -e .
vigia-ai teto          examples/teto.csv
vigia-ai idi           examples/idi.csv
vigia-ai fracionamento examples/fracionamento.csv
vigia-ai sobrepreco    examples/sobrepreco.csv
vigia-ai regional      examples/sobrepreco_regional.csv
vigia-ai opacity       examples/opacity.csv
vigia-ai compat        examples/compat.csv
vigia-ai graph         examples/graph.csv
vigia-ai semantic      examples/semantic.csv
vigia-ai benford       examples/benford.csv
vigia-ai edital        examples/edital.csv
# or, without installing:
PYTHONPATH=src python3 -m vigia_ai teto examples/teto.csv
```

All data under `examples/` is **synthetic** and labelled as such. Tests:

```bash
pip install pytest && python3 -m pytest tests/ -q
```

## One-City Mirror Kit (Paper §5.5)

National projects declare they cannot scale to municipalities for lack of data standardisation — so VIGIA-AI scales **one city at a time**. The forkable kit in [`city-kit/`](city-kit/README.md) mirrors one municipality end-to-end (official gazette, PNCP procurement, council spending) and produces the weekly **"what changed this week"** diff, with the detectors running over the mirrored procurement data:

```bash
vigia-ai city-mirror --config examples/city/city.config.json \
  --snapshot-a examples/city/snapshot-a --snapshot-b examples/city/snapshot-b \
  --markdown weekly.md --lang en
```

## Regionalised basket (Paper §5.6)

A single national basket errs in both directions: it condemns fair prices in the North (freight) and hides overpricing in the Southeast. The `regional` detector computes the Robust Z-Score against the basket of the item's **own macro-region** (N/NE/CO/SE/S), publishes the national score alongside it, and only trusts the regional basket with at least 3 quotes — below that it falls back to the national pool and records `national_fallback`. The bundled basket is **synthetic** (demonstration data).

## Portal Opacity Index (Paper §5.7)

Some portals cannot be audited at all — scanned PDFs only, no bulk download, no API, months without an update. The `opacity` detector scores a portal snapshot over ten verifiable dimensions worth 10 points each (machine-readable data, bulk download, open API, search, historical archive, text layer, LAI channel, data dictionary, open licence, timeliness), publishes the missing dimensions alongside the score, and ranks portals most opaque first: ≥80 transparent, ≥50 partial, ≥25 opaque, below 25 critical. The bundled snapshots are **synthetic** (fictitious portals spanning all four bands).

## Budget-line compatibility matrix (Paper §5.8)

Earmarked money may only buy what its purpose allows. The `compat` detector crosses each purchase against its programme's allowlist — NCM chapters of the item and CNAE divisions of the supplier — for **PNAE** (school meals), **FUNDEB** (basic education) and **SUS** (health), with double verification: when both codes are present, both must match, and a purchase with no codes is reported **unverifiable**, never assumed compatible. The bundled matrix is **synthetic** (demonstration allowlists, not a legal opinion).

## Corporate graph: cover bidding and shell companies (Paper §5.9)

Cartels are relational. The `graph` detector builds a local QSA-style graph (companies, partners, addresses, tenders) from bid records and scores each company with published weights summing to 100: shared partner (25), shared address (15), cover bidding (30 — a pair meeting in ≥2 tenders, one side winning all shared tenders, the other none), young winner (15) and thin capital (15 — total won >10× share capital). ≥50 is critical, ≥25 an alert. A signal is a qualified indication, never proof. The bundled example is **synthetic** (a critical cover pair, an alert young thin winner, a clean independent).

## Semantic standardisation prototype (Paper §5.10)

Free-text descriptions of the same item are worded differently in every tender. The `semantic` detector maps a description to the closest entry of a standardised catalogue (CATMAT/CATSER code, unit, NCM chapter) by cosine similarity over deterministic local hashing embeddings (word unigrams + character 3-grams, standard library only — no external model, no network), and extracts the explicit measure in the text. Similarity ≥0.45 standardises; 0.25–0.45 is a candidate for human review only; below 0.25 the description is unmatched and gets no code. The bundled catalogue is **synthetic** (fictitious `SYN-` codes, not the official tables).

## Local UI + dossier and draft representation (Paper §5.11)

Reports become civic action. `vigia-ai dossier report.json [more.json ...]` consolidates detector JSON reports into a deterministic Markdown **technical dossier** (per-report summary, flagged findings in full, reproducibility annex with input SHA-256, code version and parameters) and, with `--representation draft.md`, a **draft representation** to an oversight body — a draft only: blank addressee/author/signature fields, never sent or signed by the tool. `vigia-ai ui` serves a self-contained **local web UI** on 127.0.0.1 only (or `--write ui.html` for a standalone page) that summarises reports and generates the dossier entirely in the citizen's browser — no file leaves the device. A flagged finding is a qualified indication, never proof; semantic review candidates are not flagged.

## Roadmap

- **Phase 1 (MVP):** PNCP / Federal Transparency Portal / QSA connectors; deterministic splitting and overpricing engine. *(Detector engine slice delivered in this repository.)*
- **Phase 2 (Anti-Fraud Intelligence):** Semantic CATMAT/NCM standardisation by embeddings, regionalised Robust Z-Score, local corporate-graph builder, and the **central procurement platform layer (Paper §4.6)**: a single open API for all Executive spheres, built on the PNCP, with citizen-readable purchases, cross-body comparison, preventive blocking of single-brand specifications and best-offer search by technical characteristics.
- **Phase 3 (Constitutional Ceiling & Diversion of Purpose):** Court/state payroll collectors, IDI at scale, earmarked-funds compatibility matrix (PNAE/FUNDEB/SUS).
- **Phase 4 (Civic Action):** Friendly local web UI for non-technical citizens; automated generator of technical dossiers and draft representations.

See [docs/ROADMAP.md](docs/ROADMAP.md) for named sub-milestones and the honest v1.0 ruler.

## License

Code: **GNU AGPLv3** — see [LICENSE](LICENSE). The licence is part of the safeguard design: no black box may oversee another black box, and the code cannot be captured to blind alerts against specific groups. Texts (paper and manifesto) may be reproduced and adapted with attribution of this source.
