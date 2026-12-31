# Espelho de Uma Cidade — a receita (kit forkável)

> Leia em outro idioma: [English](README.md) · [Español](README.es.md)

A Operação Serenata de Amor declara, com suas próprias palavras, que não consegue escalar para estados e municípios por falta de padronização dos dados nessas esferas. E o TCE-RJ classificou **todos os 91 municípios fluminenses como "opacos"** no índice ODI Cidades. A resposta do VIGIA-AI não é uma plataforma nacional: é **escalar uma cidade por vez**, com uma receita replicável que qualquer cidadão pode forkar para a sua cidade. Este kit é essa receita.

## O que o kit faz

Espelha **um** município de ponta a ponta — Diário Oficial, licitações do PNCP e gastos da Câmara Municipal — e, toda semana, produz a página **"O que mudou esta semana"**: editais novos, contratos novos, valores alterados, atos novos do Diário e despesas novas da Câmara, comparando dois snapshots. Sobre as licitações espelhadas, rodam os detectores do VIGIA-AI (restrição de marca, fracionamento, sobrepreço). Cada arquivo e cada registro têm hash SHA-256: o relatório é reproduzível por qualquer terceiro.

## Passo a passo

1. **Fork** deste repositório (ou copie as pastas `src/`, `city-kit/` e `examples/city/`).
2. **Configure a sua cidade:** copie `city.config.example.json` para `city.config.json` na raiz do seu fork e preencha nome, UF e código IBGE (7 dígitos), além das URLs das três fontes.
3. **Onde obter cada fonte:**
   - **Diário Oficial:** o portal de atos oficiais do município; muitos municípios brasileiros já estão coletados pelo projeto Querido Diário (Open Knowledge Brasil) — exporte os atos da sua cidade em JSON ou CSV, um registro por ato, sempre com um campo `id` único.
   - **Licitações (PNCP):** o Portal Nacional de Contratações Públicas (pncp.gov.br) reúne as contratações da Lei nº 14.133/2021; exporte as licitações e contratos do seu município (filtro pelo ente/IBGE) em CSV ou JSON, um registro por item, com `id` único. Campos que ativam mais detectores: `description`, `ug`, `subelemento`, `fiscal_year`, `amount`, `category`, `price`, `reference_prices`.
   - **Câmara Municipal:** o portal da transparência da Câmara; exporte as despesas em CSV ou JSON, um registro por despesa, com `id` único.
4. **Guarde os snapshots por data:** `snapshots/<AAAA-MM-DD>/gazette.json`, `procurement.csv`, `council.csv` (JSON ou CSV; pode começar com uma fonte só).
5. **Rode o diff semanal localmente:**
   ```bash
   PYTHONPATH=src python3 -m vigia_ai city-mirror \
     --config city.config.json \
     --snapshot-a snapshots/2026-01-05 --snapshot-b snapshots/2026-01-12 \
     -o reports/2026-01-12.json --markdown reports/2026-01-12.md --lang pt
   ```
6. **Automatize no GitHub Actions:** copie `weekly-city-mirror.yml` deste kit para `.github/workflows/` do seu fork. O trabalho determinístico roda na Action, toda semana, e comita a página e o relatório JSON — sem servidor e sem custo.
7. **Publique a página da sua cidade:** ative o GitHub Pages no seu fork e publique os relatórios de `reports/` (ou sirva o Markdown onde preferir). A página semanal é a peça que o cidadão lê — e que pode virar representação ao TCE/MP com os hashes como trilha de evidência.

## Exemplo completo

`examples/city/` traz uma cidade **sintética e fictícia** com dois snapshots separados por uma semana. Rode o passo 5 contra ela para ver o diff real: 4 registros novos, 1 removido, 2 alterados — incluindo um edital com restrição de marca sinalizado pelo detector.

## Limites honestos

Um alerta é um **indício qualificado**, nunca uma condenação. O kit espelha o que as fontes publicam: se o portal da sua cidade é opaco (PDF escaneado, sem dados abertos), o espelho mostra isso — e essa opacidade, documentada com hashes e datas, já é evidência útil (veja o Índice de Opacidade, sub-marco E2 do roadmap).
