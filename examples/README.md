# Synthetic example data

All files in this directory are **synthetic, fictitious data** created only
to demonstrate and test the detectors. They do not describe any real person,
body, company or payment.

| File | Detector | Schema |
|---|---|---|
| `teto.csv` | `teto` | cpf,period,amount |
| `idi.csv` | `idi` | label,months_paid,career_recipients,career_size,mean_amount,subsidy |
| `fracionamento.csv` | `fracionamento` | ug,subelemento,fiscal_year,amount,category |
| `sobrepreco.csv` | `sobrepreco` | price,reference_prices (`;`-separated) |
| `sobrepreco_regional.csv` | `regional` | item,region,price — regionalised Robust Z-Score (Paper §5.6) against the bundled **synthetic** regional basket |
| `benford.csv` | `benford` | amount |
| `edital.csv` | `edital` | item,description |
| `compat.csv` | `compat` | program,item,ncm,cnae — budget-line x NCM/CNAE compatibility matrix (Paper §5.8) against the bundled **synthetic** demonstration allowlists for PNAE/FUNDEB/SUS, covering compatible, incompatible and unverifiable purchases |
| `semantic.csv` | `semantic` | description — CATMAT/NCM semantic standardisation prototype (Paper §5.10) over the bundled **synthetic** demonstration catalogue: standardised, human-review and unmatched descriptions, with measure extraction |
| `graph.csv` | `graph` | company,partner,address,tender,bid_amount,won,founded_months,share_capital — local corporate-graph builder (Paper §5.9) over **synthetic, fictitious** bid records: a critical linked cover-bidding pair, an alert young thinly-capitalised winner and a clean independent company |
| `opacity.csv` | `opacity` | portal,days_since_update + 9 boolean dimensions — Portal Opacity Index (Paper §5.7) over **synthetic, fictitious** portal snapshots spanning all four bands (100/65/35/20) |
| `city/` | `city-mirror` | One-City Mirror Kit example: `city.config.json` for a **synthetic, fictitious** city plus two snapshots one week apart (`snapshot-a/`, `snapshot-b/`), each with `gazette.json`, `procurement.csv` and `council.csv` — run `vigia-ai city-mirror --config examples/city/city.config.json --snapshot-a examples/city/snapshot-a --snapshot-b examples/city/snapshot-b` |
