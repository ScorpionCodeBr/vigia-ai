# One-City Mirror — the recipe (forkable kit)

> Read in another language: [Português](README.pt-BR.md) · [Español](README.es.md)

Operação Serenata de Amor declares, in its own words, that it cannot scale to states and municipalities because data at those levels is not standardised. And TCE-RJ classified **all 91 Rio de Janeiro municipalities as "opaque"** in the ODI Cidades index. VIGIA-AI's answer is not a national platform: it is to **scale one city at a time**, with a replicable recipe any citizen can fork for their own city. This kit is that recipe.

## What the kit does

It mirrors **one** municipality end-to-end — official gazette, PNCP procurement and city-council spending — and, every week, produces the **"what changed this week"** page: new tender notices, new contracts, changed values, new gazette acts and new council expenses, by comparing two snapshots. The VIGIA-AI detectors (brand restriction, expense splitting, overpricing) run over the mirrored procurement data. Every file and every record carries a SHA-256 hash: the report is reproducible by any third party.

## Step by step

1. **Fork** this repository (or copy the `src/`, `city-kit/` and `examples/city/` folders).
2. **Configure your city:** copy `city.config.example.json` to `city.config.json` at the root of your fork and fill in the name, state (UF) and IBGE code (7 digits), plus the URLs of the three sources.
3. **Where to get each source:**
   - **Official gazette:** the municipality's official-acts portal; many Brazilian municipalities are already collected by the Querido Diário project (Open Knowledge Brasil) — export your city's acts as JSON or CSV, one record per act, always with a unique `id` field.
   - **Procurement (PNCP):** the National Public Procurement Portal (pncp.gov.br) gathers contracting under Law No. 14,133/2021; export your municipality's tenders and contracts (filter by body/IBGE) as CSV or JSON, one record per item, with a unique `id`. Fields that enable more detectors: `description`, `ug`, `subelemento`, `fiscal_year`, `amount`, `category`, `price`, `reference_prices`.
   - **City council:** the council's transparency portal; export expenses as CSV or JSON, one record per expense, with a unique `id`.
4. **Store snapshots by date:** `snapshots/<YYYY-MM-DD>/gazette.json`, `procurement.csv`, `council.csv` (JSON or CSV; you may start with a single source).
5. **Run the weekly diff locally:**
   ```bash
   PYTHONPATH=src python3 -m vigia_ai city-mirror \
     --config city.config.json \
     --snapshot-a snapshots/2026-01-05 --snapshot-b snapshots/2026-01-12 \
     -o reports/2026-01-12.json --markdown reports/2026-01-12.md --lang en
   ```
6. **Automate with GitHub Actions:** copy this kit's `weekly-city-mirror.yml` into your fork's `.github/workflows/`. The deterministic work runs in the Action, every week, and commits the page and the JSON report — no server, no cost.
7. **Publish your city's page:** enable GitHub Pages on your fork and publish the reports under `reports/` (or serve the Markdown wherever you prefer). The weekly page is the piece the citizen reads — and it can become a representation to the audit court / public prosecutor with the hashes as the evidence trail.

## Complete example

`examples/city/` ships a **synthetic, fictitious** city with two snapshots one week apart. Run step 5 against it to see the real diff: 4 added records, 1 removed, 2 changed — including a tender notice with a brand restriction flagged by the detector.

## Honest limits

An alert is a **qualified indication**, never a conviction. The kit mirrors what the sources publish: if your city's portal is opaque (scanned PDFs, no open data), the mirror shows exactly that — and that opacity, documented with hashes and dates, is already useful evidence (see the Opacity Index, roadmap sub-milestone E2).
