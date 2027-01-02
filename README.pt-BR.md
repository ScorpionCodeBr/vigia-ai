# VIGIA-AI — Arquitetura Aberta de Fiscalização Orçamentária Contínua por Inteligência Artificial

*VIGIA-AI — Open Architecture for Continuous Public-Budget Oversight by Artificial Intelligence*
*VIGIA-AI — Arquitectura Abierta de Fiscalización Presupuestaria Continua mediante Inteligencia Artificial*

> **Nota aberta:** As ideias, a arquitetura e os métodos reunidos neste repositório são publicados para debate público e livre implementação. **Qualquer país, governo, órgão público ou regulador, instituição ou empresa pode aplicá-los e implementá-los — no todo ou em parte, no que couber à sua competência e ao seu ordenamento jurídico — adaptando-os à sua realidade, sem necessidade de autorização.**

O **VIGIA-AI** (*Verificação Inteligente de Gastos e Integridade Administrativa*) é uma arquitetura de código aberto, com motor de detecção funcional, para auditoria contínua dos gastos públicos. Combina regras determinísticas derivadas diretamente da legislação (*Compliance as Code*) com estatística robusta, IA e análise de grafos, em dois modos: **modo preventivo integrado** (bloqueio de empenhos irregulares antes da liquidação) e **modo cidadão distribuído** (software livre executável em computador comum, para que qualquer cidadão audite dados públicos e produza evidências reproduzíveis).

## O problema

A fiscalização do dinheiro público ainda é majoritariamente manual, amostral e posterior ao dano (*ex post*). Essa assimetria sustenta três patologias: (1) burla ao teto constitucional remuneratório (Art. 37, XI, CF/88) por verbas disfarçadas de indenizatórias — os *penduricalhos*; (2) desvio de finalidade de verbas vinculadas (merenda/PNAE, saúde/SUS, educação básica/FUNDEB) para compras estranhas à rubrica; e (3) fraudes em licitações — sobrepreço, cotações simuladas, editais direcionados, fracionamento de despesas e cartéis por empresas de fachada.

## Arquitetura híbrida (neuro-simbólica) em 4 camadas

| Camada | Função |
|---|---|
| **1 — ETL Aberto** | Coleta contínua de fontes oficiais (PNCP, Portal da Transparência, SIAFI, SICONFI, Diários Oficiais, Painel de Remuneração do CNJ, NF-e, QSA), com OCR de PDFs escaneados para tabelas Apache Parquet. |
| **2 — Motor Normativo Determinístico** | *Compliance as Code*: teto consolidado por CPF, trava de compatibilidade Rubrica × NCM/CATMAT/CNAE, agregação de fracionamento frente ao Art. 75 da Lei nº 14.133/2021. |
| **3 — Motor de IA e Estatística Antifraude** | Padronização semântica de preços (embeddings), Z-Score Robusto, análise de grafos/GNNs para cartéis e empresas de fachada, forense de Benford, auditor de editais por LLM. |
| **4 — Imutabilidade, Explicabilidade e Ação** | Trilhas de evidência com SHA-256 / Merkle Trees; bloqueio cautelar no modo preventivo; painéis de risco e minutas de representação no modo cidadão. |

## Vetores de fraude (resumo)

| Vetor | Método principal de detecção |
|---|---|
| Estouro do teto / penduricalhos | Consolidação por CPF + Índice de Desnaturação Indenizatória — IDI = f_t × u_c × min(1, r_s/0,20); sinaliza com f_t ≥ 0,75 e u_c ≥ 0,80 |
| Desvio de finalidade | Matriz determinística Rubrica × NCM/CNAE + classificador NLP |
| Sobrepreço / superfaturamento | Embeddings CATMAT + Z-Score Robusto: Z = 0,6745 × (P − mediana) / MAD; alerta > 2,5, crítico > 3,5 |
| Cartel / empresa de fachada | Grafos heterogêneos (QSA, endereços, lances) + GNNs |
| Fracionamento de despesa | Agregação determinística por subelemento e UG frente aos limites do Art. 75 |
| Edital direcionado | LLM auditor + RAG sobre jurisprudência do TCU e Lei nº 14.133/2021 |
| Edital de marca única | Verificador determinístico de restrição de marca (marca + marcador de exclusividade, sem cláusula de equivalência) — bloqueado preventivamente na publicação, na plataforma central (Paper §4.6) |

Detalhe completo: [docs/paper.pt-BR.md](docs/paper.pt-BR.md) · [Manifesto](MANIFESTO.pt-BR.md)

## Leia no seu idioma

| Língua | Paper | Manifesto | README |
|---|---|---|---|
| Português | [docs/paper.pt-BR.md](docs/paper.pt-BR.md) | [MANIFESTO.pt-BR.md](MANIFESTO.pt-BR.md) | este arquivo |
| English | [docs/paper.md](docs/paper.md) | [MANIFESTO.md](MANIFESTO.md) | [README.md](README.md) |
| Español | [docs/paper.es.md](docs/paper.es.md) | [MANIFESTO.es.md](MANIFESTO.es.md) | [README.es.md](README.es.md) |

Site (GitHub Pages): pastas `pt/`, `en/` e `es/` neste repositório.

## Rode os detectores do MVP

O motor determinístico da Fase 1 está implementado em Python puro (somente biblioteca padrão) em `src/vigia_ai/`, com CLI que emite relatório JSON reproduzível (SHA-256 do arquivo de entrada, versão do código, parâmetros):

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
# ou, sem instalar:
PYTHONPATH=src python3 -m vigia_ai teto examples/teto.csv
```

Todos os dados em `examples/` são **sintéticos** e rotulados como tal. Testes:

```bash
pip install pytest && python3 -m pytest tests/ -q
```

## Espelho de Uma Cidade (Paper §5.5)

Projetos nacionais declaram que não escalam para municípios por falta de padronização dos dados — então o VIGIA-AI escala **uma cidade por vez**. O kit forkável em [`city-kit/`](city-kit/README.pt-BR.md) espelha um município de ponta a ponta (Diário Oficial, licitações do PNCP, gastos da Câmara) e produz o diff semanal **"o que mudou esta semana"**, com os detectores rodando sobre as licitações espelhadas:

```bash
vigia-ai city-mirror --config examples/city/city.config.json \
  --snapshot-a examples/city/snapshot-a --snapshot-b examples/city/snapshot-b \
  --markdown semanal.md --lang pt
```

## Cesta regionalizada (Paper §5.6)

Uma cesta nacional única erra nos dois sentidos: condena preço justo no Norte (frete) e esconde sobrepreço no Sudeste. O detector `regional` calcula o Z-Score Robusto contra a cesta **da própria macrorregião** do item (N/NE/CO/SE/S), publica o escore nacional ao lado e só usa a cesta regional com no mínimo 3 cotações — abaixo disso, recai na nacional e registra `national_fallback`. A cesta embutida é **sintética** (dados de demonstração).

## Índice de Opacidade de Portais (Paper §5.7)

Alguns portais simplesmente não podem ser auditados — apenas PDFs escaneados, sem download em massa, sem API, meses sem atualização. O detector `opacity` pontua um retrato do portal em dez dimensões verificáveis de 10 pontos cada (dados legíveis por máquina, download em massa, API aberta, busca, arquivo histórico, camada de texto, canal da LAI, dicionário de dados, licença aberta, atualidade), publica as dimensões ausentes junto com o escore e ordena os portais do mais opaco ao mais transparente: ≥80 transparente, ≥50 parcial, ≥25 opaco, abaixo de 25 crítico. Os retratos embutidos são **sintéticos** (portais fictícios cobrindo as quatro faixas).

## Matriz de compatibilidade de verbas vinculadas (Paper §5.8)

Recurso carimbado só pode comprar o que a sua finalidade permite. O detector `compat` cruza cada compra com a lista branca do seu programa — capítulos NCM do item e divisões CNAE do fornecedor — para **PNAE** (merenda escolar), **FUNDEB** (educação básica) e **SUS** (saúde), com dupla verificação: quando os dois códigos estão presentes, ambos precisam combinar, e compra sem código nenhum é registrada como **não verificável**, nunca presumida compatível. A matriz embutida é **sintética** (allowlists de demonstração, não é parecer jurídico).

## Grafo societário: lances de cobertura e empresas de fachada (Paper §5.9)

Cartéis são relacionais. O detector `graph` constrói um grafo local no estilo QSA (empresas, sócios, endereços, licitações) a partir de registros de lances e pontua cada empresa com pesos publicados somando 100: sócio compartilhado (25), endereço compartilhado (15), lance de cobertura (30 — par que se encontra em ≥2 licitações, um lado vencendo todas as compartilhadas e o outro nenhuma), vencedora jovem (15) e capital magro (15 — total vencido >10× o capital social). ≥50 é crítico, ≥25 é alerta. Um sinal é indício qualificado, nunca prova. O exemplo embutido é **sintético** (um par de cobertura crítico, uma vencedora jovem de capital magro em alerta, uma independente limpa).

## Protótipo de padronização semântica (Paper §5.10)

Descrições livres do mesmo item são redigidas de formas diferentes em cada licitação. O detector `semantic` mapeia uma descrição para a entrada mais próxima de um catálogo padronizado (código CATMAT/CATSER, unidade, capítulo NCM) por similaridade de cosseno sobre embeddings locais determinísticos por hashing (unigramas de palavras + trigramas de caracteres, apenas biblioteca padrão — sem modelo externo, sem rede), e extrai a medida explícita do texto. Similaridade ≥0,45 padroniza; 0,25–0,45 é apenas candidata para revisão humana; abaixo de 0,25 a descrição fica sem correspondência e não recebe código. O catálogo embutido é **sintético** (códigos fictícios `SYN-`, não as tabelas oficiais).

## Interface local + dossiê e minuta de representação (Paper §5.11)

Relatórios viram ação cívica. `vigia-ai dossier relatorio.json [outros.json ...]` consolida relatórios JSON dos detectores em um **dossiê técnico** Markdown determinístico (resumo por relatório, achados sinalizados em texto integral, anexo de reprodutibilidade com SHA-256 da entrada, versão do código e parâmetros) e, com `--representation minuta.md`, uma **minuta de representação** a um órgão de controle — apenas minuta: campos de destinatário, autor e assinatura em branco, nunca enviada nem assinada pela ferramenta. `vigia-ai ui` serve uma **interface web local** autocontida apenas em 127.0.0.1 (ou `--write ui.html` para uma página avulsa) que resume relatórios e gera o dossiê inteiramente no navegador do cidadão — nenhum arquivo sai do aparelho. Achado sinalizado é indício qualificado, nunca prova; candidatos semânticos em revisão não são sinalizados.

## Roadmap

- **Fase 1 (MVP):** Conectores para PNCP, Portal da Transparência Federal e QSA; motor determinístico de fracionamento e sobrepreço. *(Fatia do motor de detectores entregue neste repositório.)*
- **Fase 2 (Inteligência Antifraude):** Padronização semântica CATMAT/NCM por embeddings, Z-Score Robusto regionalizado, construtor local de grafos societários e a **camada da plataforma central de licitações (Paper §4.6)**: API única e aberta para todas as esferas do Executivo, construída sobre o PNCP, com compras legíveis pelo cidadão, comparação entre entes, bloqueio preventivo de especificações de marca única e busca da melhor oferta por características técnicas.
- **Fase 3 (Teto Constitucional e Desvio de Finalidade):** Coletores de folhas de tribunais/entes estaduais, IDI em escala e matriz de compatibilidade de verbas vinculadas (PNAE/FUNDEB/SUS).
- **Fase 4 (Ação Cívica):** Interface web local amigável para cidadãos não técnicos e gerador automatizado de dossiês técnicos e minutas de representação.

Veja [docs/ROADMAP.md](docs/ROADMAP.md) para os sub-marcos nomeados e a régua honesta da v1.0.

## Licença

Código: **GNU AGPLv3** — veja [LICENSE](LICENSE). A licença faz parte do desenho de salvaguardas: nenhuma caixa-preta pode fiscalizar outra caixa-preta, e o código não pode ser capturado para cegar alertas contra grupos específicos. Os textos (paper e manifesto) podem ser reproduzidos e adaptados com indicação desta fonte.
