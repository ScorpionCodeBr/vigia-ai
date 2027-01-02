# VIGIA-AI — Arquitectura Abierta de Fiscalización Presupuestaria Continua mediante Inteligencia Artificial

*VIGIA-AI — Open Architecture for Continuous Public-Budget Oversight by Artificial Intelligence*
*VIGIA-AI — Arquitetura Aberta de Fiscalização Orçamentária Contínua por Inteligência Artificial*

> **Nota abierta:** Las ideas, la arquitectura y los métodos reunidos en este repositorio se publican para debate público y libre implementación. **Cualquier país, gobierno, órgano público o regulador, institución o empresa puede aplicarlos e implementarlos — en todo o en parte, en lo que corresponda a su competencia y a su ordenamiento jurídico — adaptándolos a su realidad, sin necesidad de autorización.**

**VIGIA-AI** (*Verificação Inteligente de Gastos e Integridade Administrativa* — Verificación Inteligente de Gastos e Integridad Administrativa) es una arquitectura de código abierto, con motor de detección funcional, para la auditoría continua del gasto público. Combina reglas deterministas derivadas directamente de la legislación (*Compliance as Code*) con estadística robusta, IA y análisis de grafos, en dos modos: **modo preventivo integrado** (bloqueo de compromisos irregulares antes de la liquidación) y **modo ciudadano distribuido** (software libre ejecutable en una computadora común, para que cualquier ciudadano audite datos públicos y produzca evidencias reproducibles).

## El problema

La fiscalización del dinero público sigue siendo mayoritariamente manual, muestral y posterior al daño (*ex post*). Esa asimetría sostiene tres patologías: (1) la burla al techo constitucional remuneratorio (Art. 37, XI, Constitución de 1988) mediante partidas disfrazadas de indemnizatorias — los *penduricalhos*; (2) la desviación de finalidad de partidas vinculadas (merienda/PNAE, salud/SUS, educación básica/FUNDEB) hacia compras ajenas a la partida; y (3) los fraudes en licitaciones — sobreprecio, cotizaciones simuladas, pliegos dirigidos, fraccionamiento de gastos y carteles mediante empresas fantasma.

## Arquitectura híbrida (neurosimbólica) en 4 capas

| Capa | Función |
|---|---|
| **1 — ETL Abierto** | Recolección continua de fuentes oficiales (PNCP, Portal de la Transparencia, SIAFI, SICONFI, Diarios Oficiales, Panel de Remuneración del CNJ, NF-e, QSA), con OCR de PDF escaneados a tablas Apache Parquet. |
| **2 — Motor Normativo Determinista** | *Compliance as Code*: techo consolidado por CPF, traba de compatibilidad Partida × NCM/CATMAT/CNAE, agregación de fraccionamiento frente al Art. 75 de la Ley nº 14.133/2021. |
| **3 — Motor de IA y Estadística Antifraude** | Estandarización semántica de precios (embeddings), Z-Score Robusto, análisis de grafos/GNN para carteles y empresas fantasma, forense de Benford, auditor de pliegos por LLM. |
| **4 — Inmutabilidad, Explicabilidad y Acción** | Rastros de evidencia con SHA-256 / Merkle Trees; bloqueo cautelar en el modo preventivo; paneles de riesgo y borradores de representación en el modo ciudadano. |

## Vectores de fraude (resumen)

| Vector | Método principal de detección |
|---|---|
| Superación del techo / complementos disfrazados | Consolidación por CPF + Índice de Desnaturalización Indemnizatoria — IDI = f_t × u_c × min(1, r_s/0,20); señala con f_t ≥ 0,75 y u_c ≥ 0,80 |
| Desviación de finalidad | Matriz determinista Partida × NCM/CNAE + clasificador NLP |
| Sobreprecio / sobrefacturación | Embeddings CATMAT + Z-Score Robusto: Z = 0,6745 × (P − mediana) / MAD; alerta > 2,5, crítico > 3,5 |
| Cartel / empresa fantasma | Grafos heterogéneos (QSA, direcciones, ofertas) + GNN |
| Fraccionamiento de gasto | Agregación determinista por subelemento y unidad gestora frente a los límites del Art. 75 |
| Pliego direccionado | LLM auditor + RAG sobre jurisprudencia del TCU y Ley nº 14.133/2021 |
| Pliego de marca única | Verificador determinista de restricción de marca (marca + marcador de exclusividad, sin cláusula de equivalencia) — bloqueado preventivamente en la publicación, en la plataforma central (Artículo §4.6) |

Detalle completo: [docs/paper.es.md](docs/paper.es.md) · [Manifiesto](MANIFESTO.es.md)

## Lea en su idioma

| Lengua | Artículo | Manifiesto | README |
|---|---|---|---|
| Español | [docs/paper.es.md](docs/paper.es.md) | [MANIFESTO.es.md](MANIFESTO.es.md) | este archivo |
| English | [docs/paper.md](docs/paper.md) | [MANIFESTO.md](MANIFESTO.md) | [README.md](README.md) |
| Português | [docs/paper.pt-BR.md](docs/paper.pt-BR.md) | [MANIFESTO.pt-BR.md](MANIFESTO.pt-BR.md) | [README.pt-BR.md](README.pt-BR.md) |

Sitio (GitHub Pages): carpetas `pt/`, `en/` y `es/` en este repositorio.

## Ejecute los detectores del MVP

El motor determinista de la Fase 1 está implementado en Python puro (solo biblioteca estándar) en `src/vigia_ai/`, con una CLI que emite un informe JSON reproducible (SHA-256 del archivo de entrada, versión del código, parámetros):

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
# o, sin instalar:
PYTHONPATH=src python3 -m vigia_ai teto examples/teto.csv
```

Todos los datos en `examples/` son **sintéticos** y están rotulados como tales. Pruebas:

```bash
pip install pytest && python3 -m pytest tests/ -q
```

## Espejo de Una Ciudad (Artículo §5.5)

Los proyectos nacionales declaran que no escalan a los municipios por falta de estandarización de los datos — por eso VIGIA-AI escala **una ciudad a la vez**. El kit bifurcable en [`city-kit/`](city-kit/README.es.md) espeja un municipio de punta a punta (Diario Oficial, licitaciones del PNCP, gastos del Concejo) y produce el diff semanal **"qué cambió esta semana"**, con los detectores corriendo sobre las licitaciones espejadas:

```bash
vigia-ai city-mirror --config examples/city/city.config.json \
  --snapshot-a examples/city/snapshot-a --snapshot-b examples/city/snapshot-b \
  --markdown semanal.md --lang es
```

## Cesta regionalizada (Artículo §5.6)

Una cesta nacional única yerra en ambos sentidos: condena precios justos en el Norte (flete) y esconde sobreprecios en el Sudeste. El detector `regional` calcula el Z-Score Robusto contra la cesta **de la propia macrorregión** del ítem (N/NE/CO/SE/S), publica el puntaje nacional al lado y solo usa la cesta regional con un mínimo de 3 cotizaciones — por debajo de eso, recae en la nacional y registra `national_fallback`. La cesta incluida es **sintética** (datos de demostración).

## Índice de Opacidad de Portales (Artículo §5.7)

Algunos portales simplemente no pueden auditarse: solo PDF escaneados, sin descarga masiva, sin API, meses sin actualización. El detector `opacity` puntúa una instantánea del portal en diez dimensiones verificables de 10 puntos cada una (datos legibles por máquina, descarga masiva, API abierta, búsqueda, archivo histórico, capa de texto, canal de la LAI, diccionario de datos, licencia abierta, actualidad), publica las dimensiones ausentes junto con el puntaje y ordena los portales del más opaco al más transparente: ≥80 transparente, ≥50 parcial, ≥25 opaco, por debajo de 25 crítico. Las instantáneas incluidas son **sintéticas** (portales ficticios que cubren las cuatro bandas).

## Matriz de compatibilidad de fondos etiquetados (Artículo §5.8)

El dinero etiquetado solo puede comprar lo que su finalidad permite. El detector `compat` cruza cada compra con la lista blanca de su programa — capítulos NCM del ítem y divisiones CNAE del proveedor — para **PNAE** (alimentación escolar), **FUNDEB** (educación básica) y **SUS** (salud), con doble verificación: cuando ambos códigos están presentes, ambos deben coincidir, y una compra sin ningún código se registra como **no verificable**, nunca presuntamente compatible. La matriz incluida es **sintética** (allowlists de demostración, no es un dictamen jurídico).

## Grafo societario: ofertas de cobertura y empresas fantasma (Artículo §5.9)

Los carteles son relacionales. El detector `graph` construye un grafo local al estilo QSA (empresas, socios, direcciones, licitaciones) a partir de registros de ofertas y puntúa cada empresa con pesos publicados que suman 100: socio compartido (25), dirección compartida (15), oferta de cobertura (30 — par que se encuentra en ≥2 licitaciones, un lado ganando todas las compartidas y el otro ninguna), ganadora joven (15) y capital escaso (15 — total ganado >10× el capital social). ≥50 es crítico, ≥25 es alerta. Una señal es un indicio cualificado, nunca una prueba. El ejemplo incluido es **sintético** (un par de cobertura crítico, una ganadora joven de capital escaso en alerta, una independiente limpia).

## Prototipo de estandarización semántica (Artículo §5.10)

Las descripciones libres del mismo artículo se redactan de formas distintas en cada licitación. El detector `semantic` asigna una descripción a la entrada más cercana de un catálogo estandarizado (código CATMAT/CATSER, unidad, capítulo NCM) por similitud de coseno sobre embeddings locales determinísticos por hashing (unigramas de palabras + trigramas de caracteres, solo biblioteca estándar — sin modelo externo, sin red), y extrae la medida explícita del texto. Una similitud ≥0,45 estandariza; 0,25–0,45 es solo candidata para revisión humana; por debajo de 0,25 la descripción queda sin correspondencia y no recibe código. El catálogo incluido es **sintético** (códigos ficticios `SYN-`, no las tablas oficiales).

## Interfaz local + expediente y borrador de representación (Artículo §5.11)

Los informes se convierten en acción cívica. `vigia-ai dossier informe.json [otros.json ...]` consolida informes JSON de los detectores en un **expediente técnico** Markdown determinístico (resumen por informe, hallazgos señalados en texto íntegro, anexo de reproducibilidad con SHA-256 de la entrada, versión del código y parámetros) y, con `--representation borrador.md`, un **borrador de representación** ante un órgano de control — solo un borrador: campos de destinatario, autor y firma en blanco, nunca enviado ni firmado por la herramienta. `vigia-ai ui` sirve una **interfaz web local** autocontenida solo en 127.0.0.1 (o `--write ui.html` para una página suelta) que resume informes y genera el expediente por completo en el navegador del ciudadano — ningún archivo sale del dispositivo. Un hallazgo señalado es un indicio calificado, nunca una prueba; los candidatos semánticos en revisión no se señalan.

## Hoja de ruta

- **Fase 1 (MVP):** Conectores para PNCP, Portal de la Transparencia Federal y QSA; motor determinista de fraccionamiento y sobreprecio. *(Porción del motor de detectores entregada en este repositorio.)*
- **Fase 2 (Inteligencia Antifraude):** Estandarización semántica CATMAT/NCM por embeddings, Z-Score Robusto regionalizado, constructor local de grafos societarios y la **capa de la plataforma central de licitaciones (Artículo §4.6)**: API única y abierta para todas las esferas del Ejecutivo, construida sobre el PNCP, con compras legibles por el ciudadano, comparación entre entes, bloqueo preventivo de especificaciones de marca única y búsqueda de la mejor oferta por características técnicas.
- **Fase 3 (Techo Constitucional y Desviación de Finalidad):** Colectores de nóminas de tribunales/entes estatales, IDI a escala y matriz de compatibilidad de partidas vinculadas (PNAE/FUNDEB/SUS).
- **Fase 4 (Acción Cívica):** Interfaz web local amigable para ciudadanos no técnicos y generador automatizado de expedientes técnicos y borradores de representación.

Vea [docs/ROADMAP.md](docs/ROADMAP.md) para los sub-hitos nombrados y la regla honesta de la v1.0.

## Licencia

Código: **GNU AGPLv3** — vea [LICENSE](LICENSE). La licencia forma parte del diseño de salvaguardas: ninguna caja negra puede fiscalizar a otra caja negra, y el código no puede ser capturado para cegar alertas contra grupos específicos. Los textos (artículo y manifiesto) pueden reproducirse y adaptarse con indicación de esta fuente.
