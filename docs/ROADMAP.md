# VIGIA-AI Roadmap — named sub-milestones and the honest v1.0 ruler

## The ruler (read this first)

**v1.0 = design + paper + detector engine + simulations/tests + trilingual site.**
100% of v1.0 is software and text that this project controls on its own
("only us and code"): no sub-milestone depends on hardware, public bodies,
suppliers, calendars, external reviewers or adoption by anyone. Connectors
against live government portals, field pilots and institutional integrations
are **post-v1.0** work and are never counted in the v1.0 denominator.

An alert is a qualified indication, never a conviction; nothing here claims
that fraud has been *proven* in any real case. All bundled data is synthetic.

## Denominator: 20 sub-milestones

### A. Paper, manifesto and site (5)
- [x] A1 — Technical-legal paper in Portuguese (canonical source)
- [x] A2 — Full English translation of paper + manifesto
- [x] A3 — Full Spanish translation of paper + manifesto
- [x] A4 — Manifesto separated in the three languages
- [x] A5 — Trilingual GitHub Pages site (pt/en/es) with language switcher

### B. Deterministic detector engine — Phase 1 slice (6)
- [x] B1 — Consolidated ceiling per CPF (Art. 37, XI) detector
- [x] B2 — IDI index: IDI = f_t × u_c × min(1, r_s/0.20), thresholds f_t ≥ 0.75, u_c ≥ 0.80
- [x] B3 — Expense-splitting aggregation vs. Art. 75, Law 14,133/2021 limits
- [x] B4 — Robust Z-Score overpricing: Z = 0.6745 × (P − median)/MAD; alert > 2.5, critical > 3.5
- [x] B5 — Benford first-digit forensic check (chi-square + MAD conformity)
- [x] B6 — CLI emitting reproducible JSON reports (input SHA-256, code version, parameters)

### C. Tests and reproducibility (3)
- [x] C1 — Unit tests for every detector, including edge cases (MAD = 0, empty input)
- [x] C2 — Synthetic, clearly labelled example datasets for every detector
- [x] C3 — CI workflow running the test suite on every push

### D. Phase 2 — Anti-fraud intelligence (3, post-MVP engine work)
- [ ] D1 — CATMAT/NCM semantic standardisation prototype (embeddings, local model)
- [ ] D2 — Regionalised reference basket + regionalised Robust Z-Score
- [ ] D3 — Local corporate-graph builder (QSA-style synthetic graphs) with cover-bidding and shell-company heuristics

### E. Phase 3 and 4 — ceiling at scale and civic action (3)
- [ ] E1 — Budget-line × NCM/CNAE compatibility matrix (PNAE/FUNDEB/SUS allowlists) as a deterministic detector
- [ ] E2 — Portal Opacity Index over synthetic portal snapshots
- [ ] E3 — Local web UI + dossier/draft-representation generator from detector reports

**Progress on this ruler: 14 / 20 sub-milestones = 70% of v1.0.**

## Versioning

Semantic versioning. The package starts at 0.1.0 (Phase 1 detector slice).
Version 1.0.0 is declared only when all 20 sub-milestones above are complete
and tested — never by calendar.
