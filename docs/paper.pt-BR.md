# VIGIA-AI — Paper Técnico-Jurídico

## Arquitetura Aberta de Fiscalização Orçamentária Contínua por Inteligência Artificial

### Controle Preventivo, Detecção Antifraude e Auditoria Cidadã Distribuída

**Resumo:** A fiscalização tradicional dos gastos públicos opera predominantemente de forma amostral, manual e posterior ao dano (*ex post*), gerando uma assimetria informacional que favorece desvios de finalidade, sobrepreços em licitações e burlas ao teto constitucional remuneratório. Este artigo propõe uma arquitetura computacional híbrida e de código aberto — denominada **VIGIA-AI** (*Verificação Inteligente de Gastos e Integridade Administrativa*) — que combina regras determinísticas derivadas diretamente da legislação (*Compliance as Code*) com modelos de Inteligência Artificial, estatística robusta e análise de grafos. O sistema é projetado em dois modos operacionais: (i) **modo preventivo integrado**, capaz de bloquear empenhos e compras irregulares em tempo real antes da liquidação; e (ii) **modo cidadão distribuído**, estruturado como software livre executável em computadores domésticos para que qualquer cidadão audite bases públicas, valide evidências matematicamente reproduzíveis e contribua com novos módulos de detecção via GitHub.

**Palavras-chave:** Auditoria Contínua; Inteligência Artificial; Controle Social; Direito Administrativo; Antifraude; Licitações Públicas; Transparência Computacional.

## 1. Introdução e Delimitação do Problema

O controle dos recursos públicos enfrenta um gargalo estrutural de escala. Tribunais de Contas, Ministérios Públicos e Controladorias lidam diariamente com milhões de empenhos, notas fiscais, folhas de pagamento e processos licitatórios distribuídos entre União, Estados, Municípios e Poderes autônomos. Como a capacidade humana de auditoria é finita, a fiscalização ocorre majoritariamente por amostragem ou após denúncias — quase sempre quando o erário já sofreu prejuízo de difícil reversão.

Essa limitação operacional permite a persistência de três patologias centrais na Administração Pública:

1. **Burla ao Teto Constitucional (Art. 37, XI, CF/88):** Pagamento de remunerações muito acima do limite constitucional mediante a fragmentação de rendimentos em verbas formalmente rotuladas como "indenizatórias", "eventuais" ou "retroativas" (os chamados *penduricalhos*), frequentemente observadas em folhas de tribunais, fóruns e carreiras de Estado.
2. **Desvio de Finalidade em Verbas Vinculadas:** Aplicação de recursos carimbados por lei — como dotações da merenda escolar (PNAE), saúde (SUS) ou educação básica (FUNDEB) — na aquisição de bens ou serviços totalmente estranhos à finalidade legal da rubrica.
3. **Fraudes em Licitações e Contratos Administrativos:** Superfaturamento por sobrepreço, cotações simuladas, editais direcionados a fornecedores específicos, fracionamento indevido de despesas para dispensa de licitação e formação de cartéis por meio de empresas de fachada ou grupos econômicos ocultos.

A superação desse cenário não depende apenas de mais leis, mas da tradução das normas existentes em **controle computacional contínuo, determinístico e auditável**, acessível tanto aos órgãos de controle quanto diretamente à sociedade civil.

## 2. Fundamentação Jurídica e Normativa

A viabilidade e a legitimidade de um sistema automatizado e aberto de auditoria pública ancoram-se diretamente no ordenamento jurídico brasileiro:

- **Constituição Federal de 1988 — Art. 37, *caput* e inciso XI:** Consagra os princípios da legalidade, impessoalidade, moralidade, publicidade e eficiência, e fixa o teto remuneratório do funcionalismo público.
- **Constituição Federal de 1988 — Art. 70 e Art. 74, § 2º:** Estabelece a fiscalização contábil, financeira, orçamentária, operacional e patrimonial quanto à legalidade, legitimidade e economicidade, conferindo a **qualquer cidadão**, partido político, associação ou sindicato legitimidade para denunciar irregularidades ou ilegalidades perante o Tribunal de Contas.
- **Lei nº 14.133/2021 (Nova Lei de Licitações e Contratos):** Institui o Portal Nacional de Contratações Públicas (PNCP), impõe parâmetros objetivos para pesquisa de preços (Art. 23) e estimula governança, gestão de riscos e controle preventivo baseado em dados (Art. 169).
- **Lei nº 12.527/2011 (LAI) e Lei Complementar nº 131/2009:** Determinam a disponibilização em tempo real, em formato aberto e legível por máquina, de informações pormenorizadas sobre execução orçamentária e financeira.
- **Lei Complementar nº 101/2000 (LRF), Lei nº 12.846/2013 (Anticorrupção) e Lei nº 8.429/1992 (Improbidade):** Impõem limites de gastos com pessoal, equilíbrio fiscal e tipificam fraudes a licitações, enriquecimento ilícito e lesão ao erário, definindo os fatos geradores que os relatórios do software buscam evidenciar.

## 3. Arquitetura Híbrida de Controle (Neuro-Simbólica)

Sistemas baseados exclusivamente em Grandes Modelos de Linguagem (LLMs) são inadequados para bloqueio orçamentário ou auditoria formal devido à sua natureza probabilística e suscetibilidade a alucinações. Por outro lado, sistemas puramente baseados em regras estáticas falham em detectar fraudes sofisticadas que mascaram descrições de produtos ou ocultam vínculos societários. A arquitetura proposta adota um modelo **híbrido (neuro-simbólico) em 4 camadas**:

### Camada 1: Ingestão, Extração e Padronização (ETL Aberto)

Conectores automatizados realizam coleta contínua via APIs e coletores auditáveis de fontes oficiais: PNCP, Portal da Transparência, SIAFI, SICONFI, Diários Oficiais (Querido Diário / DOU), Painel de Remuneração do CNJ, bases de notas fiscais eletrônicas (NF-e estaduais) e Quadro de Sócios e Administradores (QSA / Receita Federal). Um pipeline de OCR e extratores converte PDFs escaneados de editais, atas e contracheques em tabelas estruturadas no formato Apache Parquet.

### Camada 2: Motor Normativo Determinístico (Compliance as Code)

Regras jurídicas objetivas são codificadas como predicados verificáveis, sem ambiguidade estatística: (a) **Regra do Teto Consolidado**, somando mensalmente por CPF todas as parcelas pagas em qualquer órgão ou folha suplementar; (b) **Trava de Compatibilidade Orçamentária**, cruzando Fonte de Recurso / Programa com o código NCM, CATMAT e CNAE do item adquirido; e (c) **Regra de Fracionamento**, agregando dispensas de licitação no mesmo exercício financeiro e subelemento de despesa frente aos limites atualizados do Art. 75 da Lei nº 14.133/2021.

### Camada 3: Motor de Inteligência Artificial e Estatística Antifraude

Camada probabilística responsável por descobrir padrões não triviais, atribuir pontuações de risco (*Risk Scores*) e gerar trilhas de evidência explicáveis (XAI — *Explainable AI*), detalhada na Seção 4.

### Camada 4: Imutabilidade, Explicabilidade e Ação

Cada lote de dados coletados e cada alerta gerado recebem um *hash* criptográfico (SHA-256) encadeado em *Merkle Trees*, garantindo que qualquer auditor terceiro possa comprovar a integridade dos dados originais e reproduzir o cálculo exato. No **Modo Preventivo (Institucional/ERP)**, o motor atua antes da liquidação acionando **bloqueio cautelar automático** quando uma regra crítica é violada, exigindo justificativa formal assinada digitalmente e validação por controle interno independente. No **Modo Cidadão (Open-Source)**, o software roda localmente, gera painéis de risco e compila minutas técnicas de Notícia de Fato / Representação prontas para protocolo no MP, TCU, TCEs ou CGU.

## 4. Métodos Computacionais de Controle Antifraude e Comparação de Preços

### 4.1. Comparação Semântica de Preços e Detecção de Sobrepreço

Uma tática recorrente para burlar sistemas de comparação de preços é alterar ligeiramente a descrição do item no edital (por exemplo, *"conjunto alimentício matinal tipo A"* em vez de *"leite em pó integral 400g"*), quebrando buscas por texto exato. O método proposto opera em três etapas:

1. **Padronização via Embeddings Vetoriais:** Um modelo de linguagem treinado em português administrativo converte a descrição do item licitado em um vetor denso e o mapeia ao código padronizado mais próximo nas tabelas **CATMAT/CATSER** e **NCM**, extraindo automaticamente unidade de medida, volume/peso e especificações técnicas.
2. **Cesta de Referência Regionalizada:** Agrega preços praticados nos últimos 180 dias no Painel de Preços do Governo Federal, NF-e estaduais, Banco de Preços em Saúde (BPS), SINAPI (obras) e índices de inflação (IPCA/INPC), ajustados por fator logístico/regional e escala de compra.
3. **Pontuação por Z-Score Robusto:** Em vez de usar média e desvio padrão (facilmente distorcidos por orçamentos fraudulentos inflados), calcula-se o desvio em relação à mediana (P̃_ref) utilizando o Desvio Absoluto Mediano (MAD):

```
MAD = mediana(|P_i − P̃_ref|)
Z_robusto = 0,6745 × (P_contratado − P̃_ref) / MAD
```

Se Z_robusto > 2,5, dispara-se alerta de sobrepreço moderado para revisão. Se Z_robusto > 3,5 ou se P_contratado superar o percentil 95 do mercado regional ajustado por escala, aciona-se **Alerta Crítico / Bloqueio Cautelar**.

### 4.2. Detecção de Desvio de Finalidade (Trava Semântica de Rubricas)

Para impedir que recursos da merenda escolar, saúde ou assistência social financiem compras incompatíveis, aplica-se dupla verificação: (i) **Verificação Determinística**, na qual cada conta vinculada possui uma lista branca (*allowlist*) de capítulos NCM e códigos CNAE compatíveis — uma compra vinculada ao PNAE cujo item faturado pertença a combustíveis, móveis de luxo ou eletrônicos dispara bloqueio imediato; e (ii) **Verificação Semântica**, na qual um classificador supervisionado estima a probabilidade de aderência P(finalidade | texto do empenho) quando não há NCM detalhado no portal.

### 4.3. Auditoria de Teto Constitucional e Desmascaramento de "Penduricalhos"

Para neutralizar manobras que burlam o Art. 37, XI da CF/88, o sistema consolida remuneração base, funções comissionadas, gratificações, diárias, auxílios e pagamentos retroativos por CPF. Como verbas indenizatórias legítimas são juridicamente *eventuais* e *compensatórias*, calcula-se o **Índice de Desnaturação Indenizatória (IDI)** a partir da frequência temporal (f_t), da universalidade na carreira (u_c) e da proporção sobre o subsídio (r_s):

```
IDI = f_t × u_c × min(1, r_s / 0,20)
```

Se uma verba rotulada como "indenizatória" ou "eventual" é paga em mais de 9 dos últimos 12 meses (f_t ≥ 0,75) para mais de 80% dos membros de um tribunal (u_c ≥ 0,80), o sistema classifica a rubrica como **remuneração disfarçada**, sinalizando violação material ao teto constitucional e calculando o excedente exato acumulado.

### 4.4. Análise de Grafos para Cartéis, Empresas de Fachada e Conflito de Interesses

A base pública é modelada como um grafo heterogêneo G = (V, E), onde os vértices V representam Órgãos, Ordenadores de Despesa, Empresas (CNPJ), Sócios (CPF), Endereços, Contadores e Licitações, e as arestas E representam contratos, lances, vínculos societários e transferências. Algoritmos de detecção de comunidades e *Graph Neural Networks* (GNNs) identificam:

- **Coberturas e Rodízio em Pregões:** Empresas com sócios em comum, mesmo endereço físico, mesmo contador ou lances enviados em janelas de milissegundos alternando vitórias entre si.
- **Empresas de Fachada (Shell Companies):** CNPJ aberto há menos de 90 dias antes do edital, capital social incompatível com o valor do contrato, zero funcionários registrados (RAIS/CAGED) ou CNAE recém-alterado às vésperas da licitação.
- **Nepotismo e Conflito de Interesses:** Distância mínima no grafo (1 ou 2 saltos) entre o ordenador de despesa ou pregoeiro e o quadro societário da empresa vencedora.

### 4.5. Análise Forense Estatística e Revisão de Editais por LLMs

A **Lei de Benford** é aplicada sobre grandes volumes de notas fiscais, medições de obras e pagamentos parcelados para detectar valores inventados ou manipulados abaixo de limites de alçada. Em paralelo, um **Auditor de Cláusulas Restritivas** baseado em LLMs com recuperação normativa (jurisprudência do TCU e Lei nº 14.133/2021) lê editais recém-publicados e sinaliza exigências direcionadoras antes da abertura das propostas.

### Quadro-Resumo dos Vetores de Fraude e Mecanismos de Controle

| Vetor de Irregularidade | Método Principal de Detecção | Fontes de Dados Públicas | Ação Preventiva (Integrado) | Ação Cidadã (Open-Source) |
|---|---|---|---|---|
| **Estouro do Teto / Penduricalhos** | Consolidação por CPF + Índice de Desnaturação Indenizatória (IDI) | Portais dos Tribunais, CNJ, Portal da Transparência | Trava de folha acima do teto sem decisão judicial válida | Relatório público de excedentes e representação ao CNJ/MP |
| **Desvio de Finalidade (ex.: Merenda)** | Matriz determinística Rubrica × NCM/CNAE + Classificador NLP | SIAFI, SICONFI, NF-e, PNCP, Portais Municipais | Bloqueio automático de empenho/liquidação | Alerta de gravidade máxima com dossiê para TCE/MPF |
| **Sobrepreço / Superfaturamento** | Embeddings CATMAT + Z-Score Robusto (Mediana/MAD regional) | PNCP, Painel de Preços, BPS, SINAPI, NF-e | Retenção cautelar para justificativa de economicidade | Comparativo de mercado reproduzível e impugnação de edital |
| **Cartel / Empresa de Fachada** | Grafos heterogêneos (QSA, endereços, lances) + GNNs | Receita Federal (QSA), PNCP, Atas de Pregão, CAGED | Sinalização de impedimento prévio ao pregoeiro | Mapa visual de rede societária e denúncia ao CADE/MP |
| **Fracionamento de Despesa** | Agregação determinística acumulada por subelemento e UG | Portais de Transparência, PNCP | Bloqueio de nova dispensa ao atingir teto legal | Lista consolidada de dispensas fracionadas no exercício |
| **Edital Direcionado** | LLM Auditor + RAG sobre jurisprudência do TCU e Lei 14.133/21 | Diários Oficiais, PNCP | Revisão obrigatória pela assessoria jurídica | Minuta automática de pedido de impugnação ao edital |

### 4.6. Plataforma Central de Licitações e API Única do Poder Executivo

Como camada de plataforma sobre a qual operam os detectores deste artigo, propõe-se uma **plataforma central de licitações, acessada por uma API única e aberta, utilizada por todas as esferas do Poder Executivo** — federal, estadual e municipal. A proposta não substitui em lei o Portal Nacional de Contratações Públicas (PNCP, Lei nº 14.133/2021): ela se constrói sobre ele, como a camada operacional unificada na qual editais, propostas, atas e contratos de todos os entes executivos são publicados, consultados e auditados em um só lugar, e na qual os motores das Seções 4.1 a 4.5 se conectam diretamente.

Dessa unificação decorrem quatro efeitos estruturais:

1. **Legibilidade cidadã:** por meio da plataforma e da API, todo cidadão poderá compreender para onde estão indo os recursos públicos — cada compra de cada órgão, em linguagem e formato acessíveis, sem depender de centenas de portais incompatíveis entre si.
2. **Comparabilidade e delimitação do poder dos agentes públicos:** com todos os entes na mesma base, torna-se fácil fazer comparações entre órgãos, municípios e estados — quanto cada um paga pelo mesmo item, em que condições e de quem compra. A comparação permanente delimita estruturalmente o poder discricionário dos agentes públicos: o desvio deixa de ser invisível porque o parâmetro normal está a um clique de distância.
3. **Bloqueio preventivo de especificação por marca:** o próprio sistema licitatório impediria, já no momento da publicação do edital, a compra de computadores — ou de qualquer item — em que fosse exigido que somente uma marca pudesse participar. Especificações passam a ser justificadas exclusivamente por **características técnicas necessárias**, nunca por marca: um verificador determinístico (extensão do Auditor de Cláusulas Restritivas da Seção 4.5) examina cada descrição de item e bloqueia preventivamente textos que nomeiem marca acompanhada de restrição de exclusividade sem cláusula de equivalência ("ou equivalente").
4. **Busca da melhor oferta por características:** sobre o imenso banco de dados unificado, a própria plataforma busca as melhores ofertas conforme as características técnicas necessárias de cada compra — especificações, desempenho, prazos e condições — e não por marca, apresentando ao comprador público e ao cidadão as melhores ofertas registradas em todo o país para aquela necessidade.

## 5. Arquitetura do Software Cidadão Open-Source

Para permitir que qualquer cidadão audite o dinheiro público e implemente melhorias sem depender de infraestrutura custosa em nuvem, o software adota quatro pilares de engenharia:

1. **Execução Local em Hardware Comum (Local-First):** Uso de banco analítico embarcado (DuckDB sobre arquivos Apache Parquet), permitindo consultar milhões de linhas de empenhos em segundos em um notebook comum com 8 GB de RAM, aliado a modelos leves/quantizados (ONNX Runtime / llama.cpp) sem custos obrigatórios com APIs pagas.
2. **Arquitetura de Plugins Comunitários ("Regras como Código"):** Cada nova hipótese de fraude descoberta por contadores, advogados, jornalistas ou programadores pode ser escrita como módulo isolado em Python/SQL e submetida via *Pull Request* no GitHub, exigindo fundamentação legal, testes unitários e documentação de limitações.
3. **Reprodutibilidade Determinística:** Todo relatório inclui o identificador exato da versão do código, os parâmetros utilizados e o *hash* SHA-256 dos arquivos oficiais baixados, permitindo verificação independente por terceiros.
4. **Conformidade com a LGPD e Ética:** Processamento estrito de dados de interesse público (agentes públicos, pessoas jurídicas contratadas, sócios em bases públicas e valores orçamentários), mascarando dados sensíveis irrelevantes à auditoria.

### 5.5. Espelho de Uma Cidade: a estratégia de escala municipal

A fiscalização cidadã em escala nacional esbarra num limite declarado pelos próprios projetos que a tentaram: a Operação Serenata de Amor afirma, em sua documentação pública, não operar nas esferas estadual e municipal "por limitações técnicas" decorrentes da falta de padronização dos dados nessas esferas. O diagnóstico é confirmado pelo lado do controle externo: auditoria do TCE-RJ classificou **todos os 91 municípios fluminenses como "opacos"** no índice ODI Cidades, sem que nenhum alcançasse 10% do índice. Uma plataforma nacional única, portanto, nasce derrotada pela heterogeneidade das fontes.

A estratégia do VIGIA-AI é a inversa: **escalar uma cidade por vez**. O **Espelho de Uma Cidade** (*One-City Mirror Kit*) é um kit aberto e forkável que espelha **um único município de ponta a ponta** — (i) os atos do Diário Oficial, no espírito do projeto Querido Diário; (ii) as licitações e contratos do município no PNCP; e (iii) as despesas da Câmara Municipal — a partir de uma configuração mínima da cidade (nome, UF, código IBGE e URLs das três fontes). Cada snapshot semanal é ingerido com hash SHA-256 por arquivo e por registro, no mesmo padrão de reprodutibilidade da Seção 5, e os detectores determinísticos do motor (restrição de marca, fracionamento, sobrepreço) rodam sobre as licitações espelhadas.

O produto central do kit é o **diff semanal — "o que mudou esta semana"**: editais novos, contratos novos, valores alterados, atos novos do Diário e despesas novas da Câmara, comparando dois snapshots consecutivos e gerados como página legível pelo cidadão e como relatório JSON com hashes e parâmetros. O trabalho determinístico roda em GitHub Actions no fork de cada cidadão, sem servidor e sem custo. Em vez de uma plataforma nacional que ninguém consegue alimentar, tem-se uma **receita replicável**: cada cidade espelhada é um repositório independente, auditável e comparável — e a soma dos espelhos produz, de baixo para cima, a comparabilidade que delimita o poder discricionário dos agentes públicos (Seção 4.6). Quando o portal de uma cidade é opaco, o espelho o demonstra com datas e hashes — evidência que alimenta o Índice de Opacidade de Portais (Seção 6).

### 5.6. Cesta de referência regionalizada: o Z-Score Robusto por macrorregião

A comparação nacional de preços (Seção 4.1) carrega um viés geográfico: o Brasil tem custos logísticos estruturalmente diferentes entre macrorregiões, de modo que uma cesta nacional única erra nos dois sentidos — condena como sobrepreço um preço justo no Norte, onde o frete encarece tudo, e deixa passar sobrepreço real no Sudeste, escondido dentro da dispersão nacional. A correção é regionalizar a referência: cada item passa a ter uma **cesta de cotações por macrorregião** (N, NE, CO, SE, S), e o Z-Score Robusto do preço contratado é calculado contra a cesta **da sua própria região**, com o escore nacional publicado ao lado, no mesmo achado, para que o revisor veja exatamente o que a regionalização mudou.

A regra é determinística e auditável: a cesta regional só fundamenta o veredito com um mínimo de 3 cotações; abaixo disso, o cálculo recai sobre a cesta nacional agrupada e o achado registra expressamente a base utilizada (`national_fallback`) — nunca há substituição silenciosa de referência. O exemplo sintético do repositório mostra o efeito nos dois sentidos: um notebook a R$ 2.900 no Sudeste é crítico contra a cesta do Sudeste (Z regional 4,05) e invisível contra a cesta nacional (Z 2,25, sem alerta), enquanto arroz a R$ 33 no Norte é preço normal na sua região. Como todo o motor, a cesta regionalizada roda localmente, sem rede e sem custo, e cada relatório carrega hash do arquivo de entrada, versão do código e parâmetros.

### 5.7. Índice de Opacidade de Portais: nomear os portais que não podem ser auditados

Todo detector deste paper pressupõe dados legíveis por máquina. Quando um portal publica apenas PDFs escaneados, sem download em massa, sem API e sem atualização há meses, a fiscalização falha antes de começar — e essa falha é, ela mesma, um fato mensurável. O **Índice de Opacidade de Portais** pontua um retrato (snapshot) do portal em dez dimensões verificáveis, cada uma valendo exatamente 10 pontos: dados legíveis por máquina, download em massa, API aberta, busca, arquivo histórico, camada de texto nos documentos, canal publicado de pedidos pela Lei de Acesso à Informação (LAI), dicionário de dados, licença aberta declarada e atualidade da última atualização (pontos cheios até 30 dias, metade até 90, zero além disso). O escore é publicado com a lista das dimensões ausentes, para que cada portal saiba exatamente o que corrigir e qualquer cidadão possa recalcular o índice à mão.

As faixas são deliberadamente simples: 80 ou mais é **transparente**, de 50 a 79 **parcial**, de 25 a 49 **opaco** e abaixo de 25 **crítico** — um portal na faixa crítica não apenas dificulta a auditoria, ele a impede, o que é exatamente o descumprimento da Lei de Acesso à Informação que a Seção 6 antecipa. Dimensão ausente do retrato conta como ausente do portal, nunca como presente: a opacidade não recebe o benefício da dúvida. Como todo o motor, o índice roda localmente e de forma determinística sobre retratos — inclusive os produzidos pelo Espelho de Uma Cidade (Seção 5.5) — e os retratos embutidos no repositório são sintéticos e fictícios, cobrindo as quatro faixas (100, 65, 35 e 20 pontos).

### 5.8. Matriz de compatibilidade Rubrica × NCM/CNAE: a trava do desvio de finalidade

Recurso carimbado só pode comprar o que a sua finalidade permite — e essa pergunta tem resposta determinística quando a compra traz os códigos que ela já deveria trazer. A **Matriz de Compatibilidade Rubrica × NCM/CNAE** cruza cada compra vinculada com a lista branca (*allowlist*) do seu programa — capítulos NCM do item faturado e divisões CNAE do fornecedor — para os três programas nomeados no paper: **PNAE** (alimentação escolar: alimentos, agricultura e comércio de alimentos), **FUNDEB** (educação básica: livros, papel, material escolar e mobiliário) e **SUS** (saúde: medicamentos, instrumentos médicos e serviços de saúde). A verificação é dupla, como a Seção sobre verbas vinculadas antecipa: quando os dois códigos estão presentes, a compra só é compatível se **ambos** estiverem na lista — um código que combina nunca lava o outro; diesel faturado para a merenda é incompatível mesmo comprado de um varejista de alimentos.

Os casos-limite são declarados, nunca disfarçados: com um só código, o veredito repousa só nele e o outro campo registra a ausência; sem código nenhum, o veredito é **não verificável** — não é compatível, nem é acusado de incompatível, é um dado que faltou e que o portal deveria ter publicado. A matriz embutida no repositório é **sintética e demonstrativa**: ela implementa a estrutura e a regra, com um exemplo fictício cobrindo compras compatíveis, incompatíveis e não verificáveis nos três programas; cada implantação substitui as listas pelas allowlists vigentes dos seus programas e registra essa procedência no relatório. Como todo o motor, a matriz roda localmente, sem rede e sem custo, e cada relatório carrega hash do arquivo de entrada, versão do código e parâmetros.

### 5.9. Construtor local de grafos societários: lances de cobertura e empresas de fachada

Cartéis e empresas de fachada são fatos relacionais, invisíveis a verificações linha a linha: o mesmo sócio por trás de dois licitantes "concorrentes", o mesmo endereço, a empresa parceira que licita pregão após pregão e nunca vence, a firma fundada no semestre passado que já levou um contrato de dezoito vezes o seu capital social. O **construtor local de grafos societários** modela os registros de lances como um grafo heterogêneo no estilo QSA — empresas, sócios, endereços e licitações como nós; sociedade, localização, lance e vitória como arestas — construído inteiramente na máquina do cidadão, sem rede e sem modelo externo, e aplica heurísticas determinísticas sobre esse grafo. Cada empresa recebe sinais por presença, com pesos publicados somando 100: sócio compartilhado (25), endereço compartilhado (15), lance de cobertura (30 — um par que se encontra em pelo menos duas licitações em que um lado venceu todas as licitações compartilhadas e o outro não venceu nenhuma), vencedora jovem (15 — vitória até 12 meses após a fundação) e capital magro (15 — total vencido acima de dez vezes o capital social). Escores de 50 ou mais são **críticos**, de 25 ou mais, **alerta**.

Os dois lados do par de cobertura carregam o sinal — o vencedor habitual como beneficiário e o perdedor habitual como cobertura — porque o padrão, e não a atribuição de papéis, é o que os dados mostram. Um sinal é um **indício qualificado, nunca prova** de cartel ou de empresa de fachada: grupos legítimos compartilham sócios e endereços, e uma firma jovem pode ser simplesmente eficiente. O exemplo do repositório é **sintético e fictício**, cobrindo um par de cobertura vinculado crítico, uma vencedora jovem de capital magro em alerta e uma empresa independente limpa; uma implantação alimenta o construtor com registros reais de QSA e PNCP e registra essa procedência no relatório. Como todo o motor, cada relatório carrega hash do arquivo de entrada, versão do código e parâmetros.

### 5.10. Protótipo de padronização semântica: embeddings locais para CATMAT/NCM

Toda comparação de preços deste artigo pressupõe que descrições redigidas de formas diferentes para o mesmo item possam ser reconhecidas como o mesmo item. O **protótipo de padronização semântica** faz esse mapeamento localmente: a descrição livre de um item de licitação é convertida em um vetor denso — neste protótipo, um *embedding por hashing* determinístico sobre unigramas de palavras e trigramas de caracteres, calculado apenas com a biblioteca padrão, sem modelo externo, sem rede e sem download — e comparada por similaridade de cosseno com a entrada mais próxima de um catálogo padronizado que carrega código CATMAT/CATSER, unidade de medida e capítulo NCM. A mesma descrição sempre gera o mesmo vetor, em qualquer máquina, de modo que um mapeamento é reproduzível bit a bit; uma implantação em produção pode trocar o codificador por um modelo de linguagem treinado atrás da mesma interface. Junto ao código, o protótipo extrai a primeira medida explícita do texto (quantidade e unidade, com massa/volume preferidos em relação à embalagem, e códigos de modelo como "S10" nunca lidos como quantidades).

As regras de honestidade são o centro do protótipo: similaridade igual ou acima de 0,45 **padroniza** a descrição; entre 0,25 e 0,45, a melhor entrada é publicada apenas como **candidata para revisão humana**, nunca como correspondência; abaixo de 0,25, a descrição fica **sem correspondência e não recebe código algum** — uma semelhança fraca nunca é disfarçada de padronização. A similaridade da segunda colocada e a margem são publicadas em cada achado, para que o revisor veja quando duas entradas competem. O catálogo embutido no repositório é **sintético e fictício** (códigos de demonstração com prefixo `SYN-`, não as tabelas oficiais CATMAT/CATSER), com um exemplo cobrindo descrições padronizadas, em revisão e sem correspondência; cada implantação o substitui pelas tabelas oficiais vigentes e registra essa procedência no relatório. Como todo o motor, cada relatório carrega hash do arquivo de entrada, versão do código e parâmetros.

### 5.11. Interface web local e gerador de dossiês e minutas de representação

Detectar não basta: o cidadão não técnico precisa transformar relatórios em ação. A **interface web local** é uma página única e autocontida (CSS/JS embutidos, nenhum recurso externo, nenhuma chamada de rede) que roda inteiramente no navegador do próprio aparelho: o cidadão escolhe os arquivos JSON de relatórios dos detectores, vê o resumo — achados e sinalizados por detector — e gera o dossiê ali mesmo; nenhum arquivo sai do aparelho e não há servidor envolvido, salvo o servidor local opcional que entrega essa mesma página apenas em `127.0.0.1`. O **gerador de dossiês** consolida um ou mais relatórios em um documento técnico determinístico — os mesmos relatórios, na mesma ordem, produzem o mesmo documento, sem carimbos de tempo: resumo por relatório, os achados sinalizados em texto integral e um anexo de reprodutibilidade com o SHA-256 de cada entrada, a versão do código e os parâmetros de cada detector. A regra de sinalização é explícita e única para todos os detectores: vale o booleano do próprio achado quando ele existe (`flagged`, `flag`, `disguised_remuneration`); na falta dele, valem os níveis de alerta/crítico/incompatível/opaco ou o excesso positivo sobre o limite — e o candidato semântico em revisão **não** é sinalizado, porque pedido de revisão humana não é indício.

A **minuta de representação** é gerada sobre os mesmos achados sinalizados, com o fundamento da legitimidade cidadã (CF, art. 5º, XXXIV, "a", e art. 74, § 2º) e pedidos de apuração, correção e ciência — mas é, por construção, apenas um **rascunho**: destinatário, representante e assinatura são campos em branco, o documento declara em destaque que não foi enviado a nenhum órgão, e nada neste projeto protocola, envia ou assina qualquer coisa por ninguém. Revisar, completar, assinar e protocolar são atos do próprio cidadão, fora do software — a mesma fronteira que separa indício de prova separa minuta de representação. Como todo o motor, o gerador roda localmente, sem rede e sem custo, e os exemplos do repositório são sintéticos.

## 6. Limitações, Riscos e Salvaguardas

- **Falsos Positivos e Devido Processo Legal:** Uma anomalia estatística é um **indício qualificado**, nunca uma condenação automática. No modo preventivo, o bloqueio tem natureza estritamente *cautelar*, exigindo revisão humana motivada em prazo curto e preservando serviços essenciais como emergências hospitalares.
- **Opacidade na Origem (Dados Sujos):** Como muitos órgãos ainda publicam PDFs escaneados sem padrão, o projeto inclui um **Índice de Opacidade de Portais**, expondo publicamente quais entes descumprem a LAI.
- **Risco de Captura do Algoritmo:** A licença livre (AGPLv3), somada a auditorias comunitárias públicas e ausência de controle estatal sobre o repositório, impede que o código seja manipulado para "cegar" alertas contra grupos específicos.

## 7. Considerações Finais e Roadmap

A fiscalização contínua por Inteligência Artificial desloca o controle dos gastos públicos da confiança cega para a **verificação matemática permanente**. Ao unir regras jurídicas determinísticas, estatística resistente à manipulação e execução aberta nas mãos dos cidadãos, o custo de fraudar o erário torna-se proibitivo.

- **Fase 1 (MVP):** Conectores para PNCP, Portal da Transparência Federal e QSA; motor determinístico de fracionamento e sobrepreço simples via DuckDB.
- **Fase 2 (Inteligência Antifraude):** Padronização semântica CATMAT/NCM por embeddings, Z-Score Robusto regionalizado e construtor local de grafos societários.
- **Fase 3 (Teto Constitucional e Desvio de Finalidade):** Coletores de folhas de tribunais/entes estaduais, cálculo do IDI e matriz de compatibilidade de verbas vinculadas (PNAE/FUNDEB/SUS).
- **Fase 4 (Ação Cívica):** Interface web local amigável para cidadãos não técnicos e gerador automatizado de dossiês técnicos e minutas de representação aos órgãos de controle.

---

# Parte II — Manifesto

O Manifesto VIGIA-AI está publicado separadamente em [MANIFESTO.pt-BR.md](../MANIFESTO.pt-BR.md) (também em [inglês](../MANIFESTO.md) e [espanhol](../MANIFESTO.es.md)) e reproduzido ao final das páginas do site nas três línguas.
