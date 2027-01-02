# VIGIA-AI — Technical-Legal Paper

## An Open Architecture for Continuous Public-Budget Oversight by Artificial Intelligence

### Preventive Control, Anti-Fraud Detection and Distributed Citizen Auditing

**Abstract:** Traditional oversight of public spending operates predominantly on a sampling basis, manually and after the damage has occurred (*ex post*), creating an informational asymmetry that favours diversion of earmarked funds, overpricing in public procurement and circumvention of the constitutional pay ceiling. This article proposes a hybrid, open-source computational architecture — named **VIGIA-AI** (*Verificação Inteligente de Gastos e Integridade Administrativa* — Intelligent Verification of Spending and Administrative Integrity) — that combines deterministic rules derived directly from legislation (*Compliance as Code*) with Artificial Intelligence models, robust statistics and graph analysis. The system is designed in two operating modes: (i) an **integrated preventive mode**, capable of blocking irregular commitments and purchases in real time before settlement; and (ii) a **distributed citizen mode**, structured as free software runnable on home computers so that any citizen can audit public databases, validate mathematically reproducible evidence and contribute new detection modules via GitHub.

**Keywords:** Continuous Auditing; Artificial Intelligence; Social Control; Administrative Law; Anti-Fraud; Public Procurement; Computational Transparency.

## 1. Introduction and Delimitation of the Problem

Control over public resources faces a structural bottleneck of scale. Courts of Accounts, Public Prosecution Services and Comptroller Offices deal daily with millions of budget commitments, invoices, payrolls and procurement procedures spread across the Federal Union, States, Municipalities and autonomous Branches of government. Because human auditing capacity is finite, oversight occurs mostly by sampling or after complaints — almost always when the public treasury has already suffered damage that is difficult to reverse.

This operational limitation allows three central pathologies of Public Administration to persist:

1. **Circumvention of the Constitutional Ceiling (Art. 37, XI, Brazilian Federal Constitution of 1988):** Payment of remuneration far above the constitutional limit by fragmenting income into items formally labelled as "indemnity", "occasional" or "retroactive" payments (the so-called *penduricalhos*, or perks), frequently observed in the payrolls of courts, tribunals and State careers.
2. **Diversion of Earmarked Funds:** Application of resources legally earmarked — such as school-meal funds (PNAE), health funds (SUS) or basic-education funds (FUNDEB) — to the acquisition of goods or services entirely unrelated to the legal purpose of the budget line.
3. **Fraud in Public Procurement and Administrative Contracts:** Overbilling through overpricing, simulated quotations, tender notices tailored to specific suppliers, improper splitting of expenses to waive competitive bidding, and cartel formation through shell companies or hidden economic groups.

Overcoming this scenario does not depend only on more laws, but on translating existing norms into **continuous, deterministic and auditable computational control**, accessible both to oversight bodies and directly to civil society.

## 2. Legal and Normative Foundations

The feasibility and legitimacy of an automated, open system of public auditing are anchored directly in the Brazilian legal order:

- **Federal Constitution of 1988 — Art. 37, *caput* and item XI:** Enshrines the principles of legality, impersonality, morality, publicity and efficiency, and sets the pay ceiling for public servants.
- **Federal Constitution of 1988 — Art. 70 and Art. 74, § 2:** Establishes accounting, financial, budgetary, operational and patrimonial oversight as to legality, legitimacy and economicity, granting **any citizen**, political party, association or trade union standing to report irregularities or illegalities before the Court of Accounts.
- **Law No. 14,133/2021 (New Public Procurement and Contracts Law):** Creates the National Public Procurement Portal (PNCP), imposes objective parameters for price research (Art. 23) and encourages governance, risk management and data-based preventive control (Art. 169).
- **Law No. 12,527/2011 (Access to Information Law) and Complementary Law No. 131/2009:** Require real-time availability, in open and machine-readable format, of detailed information on budgetary and financial execution.
- **Complementary Law No. 101/2000 (Fiscal Responsibility Law), Law No. 12,846/2013 (Anti-Corruption Law) and Law No. 8,429/1992 (Administrative Improbity Law):** Impose personnel-spending limits and fiscal balance, and typify procurement fraud, illicit enrichment and damage to the public treasury, defining the triggering facts that the software's reports seek to evidence.

## 3. Hybrid Control Architecture (Neuro-Symbolic)

Systems based exclusively on Large Language Models (LLMs) are inadequate for budget blocking or formal auditing due to their probabilistic nature and susceptibility to hallucinations. Conversely, purely static rule-based systems fail to detect sophisticated fraud that masks product descriptions or hides corporate ties. The proposed architecture adopts a **hybrid (neuro-symbolic) model in 4 layers**:

### Layer 1: Ingestion, Extraction and Standardisation (Open ETL)

Automated connectors perform continuous collection via APIs and auditable scrapers from official sources: PNCP, the Transparency Portal, SIAFI, SICONFI, Official Gazettes (Querido Diário / DOU), the CNJ Remuneration Panel, state electronic invoice databases (NF-e) and the Register of Partners and Administrators (QSA / Federal Revenue Service). An OCR and extraction pipeline converts scanned PDFs of tender notices, minutes and payslips into structured tables in Apache Parquet format.

### Layer 2: Deterministic Normative Engine (Compliance as Code)

Objective legal rules are encoded as verifiable predicates, with no statistical ambiguity: (a) the **Consolidated Ceiling Rule**, summing monthly, per individual taxpayer ID (CPF), all amounts paid by any body or supplementary payroll; (b) the **Budgetary Compatibility Lock**, cross-referencing the Funding Source / Programme with the NCM, CATMAT and CNAE codes of the acquired item; and (c) the **Splitting Rule**, aggregating bidding waivers within the same fiscal year and expense sub-element against the updated limits of Art. 75 of Law No. 14,133/2021.

### Layer 3: Artificial Intelligence and Anti-Fraud Statistics Engine

The probabilistic layer responsible for discovering non-trivial patterns, assigning risk scores and generating explainable evidence trails (XAI — Explainable AI), detailed in Section 4.

### Layer 4: Immutability, Explainability and Action

Each batch of collected data and each generated alert receives a cryptographic hash (SHA-256) chained in Merkle Trees, ensuring that any third-party auditor can prove the integrity of the original data and reproduce the exact calculation. In **Preventive Mode (Institutional/ERP)**, the engine acts before settlement by triggering an **automatic precautionary block** when a critical rule is violated, requiring a formal, digitally signed justification and validation by an independent internal control unit. In **Citizen Mode (Open-Source)**, the software runs locally, generates risk dashboards and compiles technical draft complaints / representations ready for filing with the Public Prosecution Service, the Federal Court of Accounts (TCU), State Courts of Accounts (TCEs) or the Office of the Comptroller General (CGU).

## 4. Computational Methods for Anti-Fraud Control and Price Comparison

### 4.1. Semantic Price Comparison and Overpricing Detection

A recurring tactic to defeat price-comparison systems is to slightly alter the item description in the tender notice (for example, *"morning food set type A"* instead of *"whole powdered milk 400g"*), breaking exact-text searches. The proposed method operates in three steps:

1. **Standardisation via Vector Embeddings:** A language model trained on administrative Portuguese converts the tendered item's description into a dense vector and maps it to the closest standardised code in the **CATMAT/CATSER** and **NCM** tables, automatically extracting unit of measure, volume/weight and technical specifications.
2. **Regionalised Reference Basket:** Aggregates prices practised in the last 180 days in the Federal Government Price Panel, state NF-e invoices, the Health Price Bank (BPS), SINAPI (construction) and inflation indices (IPCA/INPC), adjusted by a logistical/regional factor and purchase scale.
3. **Robust Z-Score Scoring:** Instead of mean and standard deviation (easily distorted by inflated fraudulent quotes), the deviation from the median (P̃_ref) is computed using the Median Absolute Deviation (MAD):

```
MAD = median(|P_i − P̃_ref|)
Z_robust = 0.6745 × (P_contracted − P̃_ref) / MAD
```

If Z_robust > 2.5, a moderate overpricing alert is triggered for review. If Z_robust > 3.5, or if P_contracted exceeds the 95th percentile of the scale-adjusted regional market, a **Critical Alert / Precautionary Block** is triggered.

### 4.2. Detection of Diversion of Purpose (Semantic Budget-Line Lock)

To prevent school-meal, health or social-assistance resources from financing incompatible purchases, a double check is applied: (i) **Deterministic Verification**, in which each earmarked account holds an allowlist of compatible NCM chapters and CNAE codes — a purchase charged to PNAE whose invoiced item belongs to fuels, luxury furniture or electronics triggers an immediate block; and (ii) **Semantic Verification**, in which a supervised classifier estimates the adherence probability P(purpose | commitment text) when no detailed NCM is available on the portal.

### 4.3. Constitutional Ceiling Auditing and Unmasking of "Perks"

To neutralise manoeuvres that circumvent Art. 37, XI of the Constitution, the system consolidates, per CPF, base remuneration, commissioned functions, bonuses, per-diems, allowances and retroactive payments. Because legitimate indemnity payments are legally *occasional* and *compensatory*, the **Indemnity Denaturation Index (IDI)** is computed from temporal frequency (f_t), universality within the career (u_c) and proportion over the subsidy (r_s):

```
IDI = f_t × u_c × min(1, r_s / 0.20)
```

If an item labelled "indemnity" or "occasional" is paid in more than 9 of the last 12 months (f_t ≥ 0.75) to more than 80% of the members of a court (u_c ≥ 0.80), the system classifies the item as **disguised remuneration**, signalling a material violation of the constitutional ceiling and computing the exact accumulated excess.

### 4.4. Graph Analysis for Cartels, Shell Companies and Conflicts of Interest

The public database is modelled as a heterogeneous graph G = (V, E), where vertices V represent Bodies, Spending Officers, Companies (CNPJ), Partners (CPF), Addresses, Accountants and Tenders, and edges E represent contracts, bids, corporate ties and transfers. Community-detection algorithms and Graph Neural Networks (GNNs) identify:

- **Cover Bidding and Rotation in Auctions:** Companies with common partners, the same physical address, the same accountant, or bids submitted within millisecond windows alternating victories among themselves.
- **Shell Companies:** A company ID (CNPJ) opened less than 90 days before the tender notice, share capital incompatible with the contract value, zero registered employees (RAIS/CAGED), or an economic-activity code (CNAE) changed on the eve of the tender.
- **Nepotism and Conflicts of Interest:** Minimum graph distance (1 or 2 hops) between the spending officer or auctioneer and the winning company's ownership structure.

### 4.5. Statistical Forensic Analysis and Tender-Notice Review by LLMs

**Benford's Law** is applied to large volumes of invoices, construction measurements and instalment payments to detect invented or manipulated values below approval thresholds. In parallel, a **Restrictive-Clause Auditor** based on LLMs with normative retrieval (TCU case law and Law No. 14,133/2021) reads newly published tender notices and flags steering requirements before proposals are opened.

### Summary Table of Fraud Vectors and Control Mechanisms

| Irregularity Vector | Main Detection Method | Public Data Sources | Preventive Action (Integrated) | Citizen Action (Open-Source) |
|---|---|---|---|---|
| **Ceiling Breach / Perks** | Consolidation per CPF + Indemnity Denaturation Index (IDI) | Court portals, CNJ, Transparency Portal | Payroll lock above the ceiling without a valid court decision | Public report of excesses and representation to the CNJ/Public Prosecution |
| **Diversion of Purpose (e.g. School Meals)** | Deterministic Budget-Line × NCM/CNAE matrix + NLP classifier | SIAFI, SICONFI, NF-e, PNCP, Municipal Portals | Automatic block of commitment/settlement | Maximum-severity alert with dossier for the State Court of Accounts/Federal Prosecution |
| **Overpricing / Overbilling** | CATMAT embeddings + Robust Z-Score (regional Median/MAD) | PNCP, Price Panel, BPS, SINAPI, NF-e | Precautionary retention pending an economicity justification | Reproducible market comparison and tender challenge |
| **Cartel / Shell Company** | Heterogeneous graphs (QSA, addresses, bids) + GNNs | Federal Revenue (QSA), PNCP, Auction Minutes, CAGED | Prior impediment flag to the auctioneer | Visual map of the corporate network and report to CADE/Public Prosecution |
| **Expense Splitting** | Deterministic accumulated aggregation per sub-element and management unit | Transparency Portals, PNCP | Block of a new waiver upon reaching the legal ceiling | Consolidated list of split waivers in the fiscal year |
| **Steered Tender Notice** | LLM Auditor + RAG over TCU case law and Law 14,133/21 | Official Gazettes, PNCP | Mandatory review by the legal department | Automatic draft of a tender-challenge request |

### 4.6. Central Procurement Platform and a Single API for the Executive Branch

As the platform layer on which this article's detectors operate, we propose a **central procurement platform, accessed through a single open API, used by all spheres of the Executive Branch** — federal, state and municipal. The proposal does not replace the National Public Procurement Portal (PNCP, Law No. 14,133/2021) in law: it builds on it, as the unified operational layer in which tender notices, proposals, minutes and contracts of all executive entities are published, consulted and audited in one place, and into which the engines of Sections 4.1 to 4.5 plug directly.

Four structural effects follow from this unification:

1. **Citizen readability:** through the platform and the API, every citizen will be able to understand where public resources are going — every purchase by every body, in accessible language and format, without depending on hundreds of mutually incompatible portals.
2. **Comparability and delimitation of public agents' power:** with all entities in the same database, it becomes easy to make comparisons across bodies, municipalities and states — how much each one pays for the same item, under what conditions and from whom. Permanent comparison structurally delimits the discretionary power of public agents: the deviation stops being invisible because the normal benchmark is one click away.
3. **Preventive blocking of brand-based specification:** the procurement system itself would prevent, already at the moment the tender notice is published, the purchase of computers — or of any item — in which it was required that only one brand could participate. Specifications must be justified exclusively by **necessary technical characteristics**, never by brand: a deterministic checker (an extension of the Restrictive-Clause Auditor of Section 4.5) examines each item description and preventively blocks texts that name a brand together with an exclusivity restriction and no equivalence clause ("or equivalent").
4. **Best-offer search by characteristics:** over the immense unified database, the platform itself searches for the best offers according to the necessary technical characteristics of each purchase — specifications, performance, deadlines and conditions — and not by brand, presenting to the public buyer and to the citizen the best offers recorded across the whole country for that need.

## 5. Architecture of the Open-Source Citizen Software

To allow any citizen to audit public money and implement improvements without depending on costly cloud infrastructure, the software adopts four engineering pillars:

1. **Local Execution on Ordinary Hardware (Local-First):** Use of an embedded analytical database (DuckDB over Apache Parquet files), making it possible to query millions of commitment lines in seconds on an ordinary laptop with 8 GB of RAM, combined with lightweight/quantised models (ONNX Runtime / llama.cpp) with no mandatory costs for paid APIs.
2. **Community Plugin Architecture ("Rules as Code"):** Each new fraud hypothesis discovered by accountants, lawyers, journalists or programmers can be written as an isolated Python/SQL module and submitted via a *Pull Request* on GitHub, requiring legal grounding, unit tests and documentation of limitations.
3. **Deterministic Reproducibility:** Every report includes the exact identifier of the code version, the parameters used and the SHA-256 hash of the official files downloaded, allowing independent verification by third parties.
4. **LGPD Compliance and Ethics:** Strict processing of data of public interest (public agents, contracted legal entities, partners in public databases and budgetary amounts), masking sensitive data irrelevant to the audit.

### 5.5. One-City Mirror: the municipal scaling strategy

Citizen oversight at national scale runs into a limit declared by the very projects that attempted it: Operação Serenata de Amor states, in its public documentation, that it does not operate at state and municipal level "due to technical limitations" arising from the lack of data standardisation at those levels. The diagnosis is confirmed from the external-control side: a TCE-RJ audit classified **all 91 Rio de Janeiro municipalities as "opaque"** in the ODI Cidades index, with none reaching 10% of the index. A single national platform, therefore, is defeated from birth by the heterogeneity of the sources.

VIGIA-AI's strategy is the inverse: **scale one city at a time**. The **One-City Mirror Kit** is an open, forkable kit that mirrors **a single municipality end-to-end** — (i) official-gazette acts, in the spirit of the Querido Diário project; (ii) the municipality's tenders and contracts on the PNCP; and (iii) city-council expenses — from a minimal city configuration (name, state, IBGE code and the URLs of the three sources). Each weekly snapshot is ingested with a SHA-256 hash per file and per record, under the same reproducibility standard as Section 5, and the engine's deterministic detectors (brand restriction, expense splitting, overpricing) run over the mirrored procurement data.

The kit's central product is the **weekly diff — "what changed this week"**: new tender notices, new contracts, changed values, new gazette acts and new council expenses, comparing two consecutive snapshots and generated both as a citizen-readable page and as a JSON report with hashes and parameters. The deterministic work runs in GitHub Actions on each citizen's fork, with no server and no cost. Instead of a national platform nobody can feed, there is a **replicable recipe**: each mirrored city is an independent, auditable and comparable repository — and the sum of the mirrors produces, bottom-up, the comparability that delimits public agents' discretionary power (Section 4.6). When a city's portal is opaque, the mirror demonstrates it with dates and hashes — evidence that feeds the Portal Opacity Index (Section 6).

### 5.6. Regionalised reference basket: the Robust Z-Score by macro-region

National price comparison (Section 4.1) carries a geographic bias: Brazil's logistics costs differ structurally across macro-regions, so a single national basket errs in both directions — it condemns as overpricing a fair price in the North, where freight makes everything dearer, and lets real overpricing in the Southeast pass, hidden inside the national spread. The correction is to regionalise the reference: each item gets a **basket of quotes per macro-region** (N, NE, CO, SE, S), and the contracted price's Robust Z-Score is computed against the basket of **its own region**, with the national score published alongside it in the same finding, so a reviewer sees exactly what regionalisation changed.

The rule is deterministic and auditable: a regional basket grounds the verdict only with a minimum of 3 quotes; below that, the calculation falls back to the pooled national basket and the finding expressly records the basis used (`national_fallback`) — there is never a silent substitution of reference. The repository's synthetic example shows the effect in both directions: a notebook at R$ 2,900 in the Southeast is critical against the Southeast basket (regional Z 4.05) and invisible against the national basket (Z 2.25, no alert), while rice at R$ 33 in the North is a normal price in its region. Like the rest of the engine, the regionalised basket runs locally, offline and at no cost, and every report carries the input file's hash, the code version and the parameters.

### 5.7. Portal Opacity Index: naming the portals that cannot be audited

Every detector in this paper presupposes data that can be read by a machine. Where a portal publishes only scanned PDFs, with no bulk download, no API and no update for months, oversight fails before it begins — and that failure is itself a measurable fact. The **Portal Opacity Index** scores a portal snapshot over ten verifiable dimensions, each worth exactly 10 points: machine-readable data, bulk download, open API, search, historical archive, text layer in documents, a published Access-to-Information (LAI) request channel, a data dictionary, a stated open licence, and timeliness of the last update (full points up to 30 days, half up to 90, none beyond). The score is published with the list of missing dimensions, so any portal can see exactly what to fix, and any citizen can recompute the index by hand.

The bands are deliberately plain: 80 or more is **transparent**, 50 to 79 **partial**, 25 to 49 **opaque**, and below 25 **critical** — a portal in the critical band does not merely hinder auditing, it prevents it, which is precisely the non-compliance with the Access to Information Law that Section 6 anticipates. A dimension absent from the snapshot counts as absent from the portal, never as present: opacity is not given the benefit of the doubt. Like the rest of the engine, the index runs locally and deterministically over snapshots — including the snapshots produced by the One-City Mirror (Section 5.5) — and the repository's bundled snapshots are synthetic and fictitious, spanning all four bands (100, 65, 35 and 20 points).

### 5.8. Budget-line x NCM/CNAE compatibility matrix: the diversion-of-purpose lock

Earmarked money may only buy what its purpose allows — and that question has a deterministic answer when the purchase carries the codes it should already carry. The **Budget-Line x NCM/CNAE Compatibility Matrix** crosses each earmarked purchase against its programme's allowlist — NCM chapters of the invoiced item and CNAE divisions of the supplier — for the three programmes named in this paper: **PNAE** (school meals: food, agriculture and food trade), **FUNDEB** (basic education: books, paper, school material and furniture) and **SUS** (health: medicines, medical instruments and health services). The verification is double, as the earmarked-funds discussion anticipates: when both codes are present, the purchase is compatible only if **both** are on the list — one matching code never launders the other; diesel invoiced to school meals is incompatible even when bought from a food retailer.

The edge cases are declared, never disguised: with only one code, the verdict rests on that code alone and the other field records the absence; with no code at all, the verdict is **unverifiable** — not compatible, and not accused of being incompatible, but a datum that is missing and that the portal should have published. The matrix bundled in the repository is **synthetic and demonstrative**: it implements the structure and the rule, with a fictitious example covering compatible, incompatible and unverifiable purchases across the three programmes; each deployment replaces the lists with the allowlists in force for its own programmes and records that provenance in its report. Like the rest of the engine, the matrix runs locally, offline and at no cost, and every report carries the input file's hash, the code version and the parameters.

### 5.9. Local corporate-graph builder: cover bidding and shell companies

Cartels and shells are relational facts, invisible to row-by-row checks: the same partner behind two "competing" bidders, the same address, the partner company that bids in tender after tender and never wins, the firm founded last semester that already took a contract worth eighteen times its share capital. The **local corporate-graph builder** models bid records as a QSA-style heterogeneous graph — companies, partners, addresses and tenders as nodes; partnership, location, bidding and winning as edges — built entirely on the citizen's machine, with no network and no external model, and applies deterministic heuristics over that graph. Each company receives presence-based signals with published weights summing to 100: shared partner (25), shared address (15), cover bidding (30 — a pair meeting in at least two tenders where one side won every shared tender and the other won none), young winner (15 — a win within 12 months of founding) and thin capital (15 — total won above ten times the share capital). Scores of 50 or more are **critical**, 25 or more an **alert**.

Both sides of a cover pair carry the signal — the habitual winner as beneficiary and the habitual loser as the cover — because the pattern, not a role assignment, is what the data shows. A signal is a **qualified indication, never proof** of a cartel or a shell company: legitimate groups share partners and addresses, and a young firm may simply be efficient. The repository's example is **synthetic and fictitious**, covering a critical linked cover pair, an alert young thinly-capitalised winner and a clean independent company; a deployment feeds the builder with real QSA and PNCP records and records that provenance in its report. Like the rest of the engine, every report carries the input file's hash, the code version and the parameters.

### 5.10. Semantic standardisation prototype: local embeddings for CATMAT/NCM

Every price comparison in this paper presupposes that differently worded descriptions of the same item can be recognised as the same item. The **semantic standardisation prototype** performs that mapping locally: a free-text tender description is converted into a dense vector — in this prototype, a deterministic *hashing embedding* over word unigrams and character 3-grams, computed with the standard library only, with no external model, no network and no download — and matched by cosine similarity to the closest entry of a standardised catalogue carrying a CATMAT/CATSER code, a unit of measure and an NCM chapter. The same description always yields the same vector, on any machine, so a mapping is reproducible bit-for-bit; a production deployment can swap the encoder for a trained language model behind the same interface. Alongside the code, the prototype extracts the first explicit measure in the text (quantity and unit, with mass/volume preferred over packaging, and model codes such as "S10" never read as quantities).

The honesty rules are the point of the prototype: similarity at or above 0.45 **standardises** the description; between 0.25 and 0.45 the best entry is published only as a **candidate for human review**, never as a match; below 0.25 the description is **unmatched and receives no code at all** — a weak resemblance is never dressed up as a standardisation. The runner-up similarity and the margin are published with every finding, so a reviewer can see when two entries compete. The catalogue bundled in the repository is **synthetic and fictitious** (demonstration codes with a `SYN-` prefix, not the official CATMAT/CATSER tables), with an example covering standardised, review and unmatched descriptions; each deployment replaces it with the official tables in force and records that provenance in its report. Like the rest of the engine, every report carries the input file's hash, the code version and the parameters.

### 5.11. Local web UI and dossier / draft-representation generator

Detection is not enough: the non-technical citizen must be able to turn reports into action. The **local web UI** is a single self-contained page (inline CSS/JS, no external resources, no network calls) that runs entirely in the browser of the citizen's own device: the citizen picks detector report JSON files, sees the summary — findings and flagged findings per detector — and generates the dossier right there; no file leaves the device and no server is involved, apart from the optional local server that serves that same page on `127.0.0.1` only. The **dossier generator** consolidates one or more reports into a deterministic technical document — the same reports in the same order produce the same document, with no timestamps: a per-report summary, the flagged findings in full, and a reproducibility annex with each input's SHA-256, the code version and each detector's parameters. The flagged rule is explicit and single across all detectors: the finding's own boolean wins when present (`flagged`, `flag`, `disguised_remuneration`); otherwise the alert/critical/incompatible/opaque levels or a positive excess over the limit count — and a semantic review candidate is **not** flagged, because a request for human review is not an indication.

The **draft representation** is generated over the same flagged findings, with the basis of citizen standing (Federal Constitution, art. 5, XXXIV, "a", and art. 74, para. 2) and requests for investigation, correction and notice — but it is, by construction, only a **draft**: addressee, representative and signature are blank fields, the document states prominently that it has not been sent to any body, and nothing in this project files, sends or signs anything for anyone. Reviewing, completing, signing and filing are the citizen's own acts, outside the software — the same boundary that separates indication from proof separates a draft from a representation. Like the rest of the engine, the generator runs locally, offline and at no cost, and the repository's examples are synthetic.

## 6. Limitations, Risks and Safeguards

- **False Positives and Due Process:** A statistical anomaly is a **qualified indication**, never an automatic conviction. In preventive mode, the block is strictly *precautionary* in nature, requiring reasoned human review within a short deadline and preserving essential services such as hospital emergencies.
- **Opacity at the Source (Dirty Data):** Because many bodies still publish scanned PDFs without any standard, the project includes a **Portal Opacity Index**, publicly exposing which entities fail to comply with the Access to Information Law.
- **Risk of Algorithm Capture:** The free licence (AGPLv3), combined with public community audits and the absence of State control over the repository, prevents the code from being manipulated to "blind" alerts against specific groups.

## 7. Final Considerations and Roadmap

Continuous oversight by Artificial Intelligence shifts control of public spending from blind trust to **permanent mathematical verification**. By uniting deterministic legal rules, manipulation-resistant statistics and open execution in citizens' hands, the cost of defrauding the public treasury becomes prohibitive.

- **Phase 1 (MVP):** Connectors for PNCP, the Federal Transparency Portal and QSA; deterministic splitting and simple overpricing engine via DuckDB.
- **Phase 2 (Anti-Fraud Intelligence):** Semantic CATMAT/NCM standardisation by embeddings, regionalised Robust Z-Score and a local corporate-graph builder.
- **Phase 3 (Constitutional Ceiling and Diversion of Purpose):** Collectors for court/state-entity payrolls, IDI computation and the compatibility matrix for earmarked funds (PNAE/FUNDEB/SUS).
- **Phase 4 (Civic Action):** A friendly local web interface for non-technical citizens and an automated generator of technical dossiers and draft representations to oversight bodies.

---

# Part II — Manifesto

The VIGIA-AI Manifesto is published separately in [MANIFESTO.md](../MANIFESTO.md) (also in [Portuguese](../MANIFESTO.pt-BR.md) and [Spanish](../MANIFESTO.es.md)) and reproduced at the end of the website pages in all three languages.
