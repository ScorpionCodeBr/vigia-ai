# VIGIA-AI — Artículo Técnico-Jurídico

## Arquitectura Abierta de Fiscalización Presupuestaria Continua mediante Inteligencia Artificial

### Control Preventivo, Detección Antifraude y Auditoría Ciudadana Distribuida

**Resumen:** La fiscalización tradicional del gasto público opera predominantemente de forma muestral, manual y posterior al daño (*ex post*), generando una asimetría informacional que favorece desviaciones de finalidad, sobreprecios en licitaciones y burlas al techo constitucional remuneratorio. Este artículo propone una arquitectura computacional híbrida y de código abierto — denominada **VIGIA-AI** (*Verificação Inteligente de Gastos e Integridade Administrativa* — Verificación Inteligente de Gastos e Integridad Administrativa) — que combina reglas deterministas derivadas directamente de la legislación (*Compliance as Code*) con modelos de Inteligencia Artificial, estadística robusta y análisis de grafos. El sistema está diseñado en dos modos operativos: (i) **modo preventivo integrado**, capaz de bloquear compromisos y compras irregulares en tiempo real antes de la liquidación; y (ii) **modo ciudadano distribuido**, estructurado como software libre ejecutable en computadoras domésticas para que cualquier ciudadano audite bases públicas, valide evidencias matemáticamente reproducibles y contribuya con nuevos módulos de detección vía GitHub.

**Palabras clave:** Auditoría Continua; Inteligencia Artificial; Control Social; Derecho Administrativo; Antifraude; Licitaciones Públicas; Transparencia Computacional.

## 1. Introducción y Delimitación del Problema

El control de los recursos públicos enfrenta un cuello de botella estructural de escala. Tribunales de Cuentas, Ministerios Públicos y Contralorías lidian diariamente con millones de compromisos, facturas, nóminas y procesos licitatorios distribuidos entre la Unión, los Estados, los Municipios y los Poderes autónomos. Como la capacidad humana de auditoría es finita, la fiscalización ocurre mayoritariamente por muestreo o tras denuncias — casi siempre cuando el erario ya sufrió un perjuicio de difícil reversión.

Esa limitación operativa permite la persistencia de tres patologías centrales en la Administración Pública:

1. **Burla al Techo Constitucional (Art. 37, XI, Constitución Federal de 1988):** Pago de remuneraciones muy por encima del límite constitucional mediante la fragmentación de ingresos en partidas formalmente rotuladas como "indemnizatorias", "eventuales" o "retroactivas" (los llamados *penduricalhos*, o complementos abusivos), frecuentemente observadas en nóminas de tribunales, juzgados y carreras de Estado.
2. **Desviación de Finalidad en Partidas Vinculadas:** Aplicación de recursos marcados por ley — como dotaciones de la merienda escolar (PNAE), salud (SUS) o educación básica (FUNDEB) — en la adquisición de bienes o servicios totalmente ajenos a la finalidad legal de la partida.
3. **Fraudes en Licitaciones y Contratos Administrativos:** Sobrefacturación por sobreprecio, cotizaciones simuladas, pliegos dirigidos a proveedores específicos, fraccionamiento indebido de gastos para dispensar la licitación y formación de carteles por medio de empresas fantasma o grupos económicos ocultos.

La superación de este escenario no depende solo de más leyes, sino de la traducción de las normas existentes en **control computacional continuo, determinista y auditable**, accesible tanto a los órganos de control como directamente a la sociedad civil.

## 2. Fundamentación Jurídica y Normativa

La viabilidad y la legitimidad de un sistema automatizado y abierto de auditoría pública se anclan directamente en el ordenamiento jurídico brasileño:

- **Constitución Federal de 1988 — Art. 37, *caput* e inciso XI:** Consagra los principios de legalidad, impersonalidad, moralidad, publicidad y eficiencia, y fija el techo remuneratorio de los funcionarios públicos.
- **Constitución Federal de 1988 — Art. 70 y Art. 74, § 2º:** Establece la fiscalización contable, financiera, presupuestaria, operativa y patrimonial en cuanto a legalidad, legitimidad y economicidad, confiriendo a **cualquier ciudadano**, partido político, asociación o sindicato legitimidad para denunciar irregularidades o ilegalidades ante el Tribunal de Cuentas.
- **Ley nº 14.133/2021 (Nueva Ley de Licitaciones y Contratos):** Instituye el Portal Nacional de Contrataciones Públicas (PNCP), impone parámetros objetivos para la investigación de precios (Art. 23) y estimula la gobernanza, la gestión de riesgos y el control preventivo basado en datos (Art. 169).
- **Ley nº 12.527/2011 (Ley de Acceso a la Información) y Ley Complementaria nº 131/2009:** Determinan la disponibilidad en tiempo real, en formato abierto y legible por máquina, de información detallada sobre la ejecución presupuestaria y financiera.
- **Ley Complementaria nº 101/2000 (Ley de Responsabilidad Fiscal), Ley nº 12.846/2013 (Anticorrupción) y Ley nº 8.429/1992 (Improbidad):** Imponen límites de gasto de personal y equilibrio fiscal, y tipifican fraudes a licitaciones, enriquecimiento ilícito y lesión al erario, definiendo los hechos generadores que los informes del software buscan evidenciar.

## 3. Arquitectura Híbrida de Control (Neurosimbólica)

Los sistemas basados exclusivamente en Grandes Modelos de Lenguaje (LLM) son inadecuados para el bloqueo presupuestario o la auditoría formal debido a su naturaleza probabilística y su susceptibilidad a las alucinaciones. Por otro lado, los sistemas puramente basados en reglas estáticas fallan en detectar fraudes sofisticadas que enmascaran descripciones de productos u ocultan vínculos societarios. La arquitectura propuesta adopta un modelo **híbrido (neurosimbólico) en 4 capas**:

### Capa 1: Ingestión, Extracción y Estandarización (ETL Abierto)

Conectores automatizados realizan recolección continua vía API y colectores auditables de fuentes oficiales: PNCP, Portal de la Transparencia, SIAFI, SICONFI, Diarios Oficiales (Querido Diário / DOU), Panel de Remuneración del CNJ, bases de facturas electrónicas (NF-e estatales) y Cuadro de Socios y Administradores (QSA / Hacienda Federal). Una canalización de OCR y extractores convierte PDF escaneados de pliegos, actas y recibos de sueldo en tablas estructuradas en formato Apache Parquet.

### Capa 2: Motor Normativo Determinista (Compliance as Code)

Reglas jurídicas objetivas se codifican como predicados verificables, sin ambigüedad estadística: (a) **Regla del Techo Consolidado**, sumando mensualmente por CPF todas las partidas pagadas en cualquier órgano o nómina suplementaria; (b) **Traba de Compatibilidad Presupuestaria**, cruzando Fuente de Recurso / Programa con el código NCM, CATMAT y CNAE del artículo adquirido; y (c) **Regla de Fraccionamiento**, agregando dispensas de licitación en el mismo ejercicio financiero y subelemento de gasto frente a los límites actualizados del Art. 75 de la Ley nº 14.133/2021.

### Capa 3: Motor de Inteligencia Artificial y Estadística Antifraude

Capa probabilística responsable de descubrir patrones no triviales, asignar puntuaciones de riesgo (*Risk Scores*) y generar rastros de evidencia explicables (XAI — *Explainable AI*), detallada en la Sección 4.

### Capa 4: Inmutabilidad, Explicabilidad y Acción

Cada lote de datos recolectados y cada alerta generada reciben un *hash* criptográfico (SHA-256) encadenado en *Merkle Trees*, garantizando que cualquier auditor tercero pueda comprobar la integridad de los datos originales y reproducir el cálculo exacto. En el **Modo Preventivo (Institucional/ERP)**, el motor actúa antes de la liquidación activando un **bloqueo cautelar automático** cuando se viola una regla crítica, exigiendo justificación formal firmada digitalmente y validación por un control interno independiente. En el **Modo Ciudadano (Open-Source)**, el software se ejecuta localmente, genera paneles de riesgo y compila borradores técnicos de Noticia de Hecho / Representación listos para su protocolo en el Ministerio Público, TCU, Tribunales de Cuentas estatales o CGU.

## 4. Métodos Computacionales de Control Antifraude y Comparación de Precios

### 4.1. Comparación Semántica de Precios y Detección de Sobreprecio

Una táctica recurrente para burlar los sistemas de comparación de precios es alterar ligeramente la descripción del artículo en el pliego (por ejemplo, *"conjunto alimentario matinal tipo A"* en vez de *"leche en polvo integral 400g"*), rompiendo las búsquedas por texto exacto. El método propuesto opera en tres etapas:

1. **Estandarización mediante Embeddings Vectoriales:** Un modelo de lenguaje entrenado en portugués administrativo convierte la descripción del artículo licitado en un vector denso y lo mapea al código estandarizado más cercano en las tablas **CATMAT/CATSER** y **NCM**, extrayendo automáticamente unidad de medida, volumen/peso y especificaciones técnicas.
2. **Cesta de Referencia Regionalizada:** Agrega precios practicados en los últimos 180 días en el Panel de Precios del Gobierno Federal, NF-e estatales, Banco de Precios en Salud (BPS), SINAPI (obras) e índices de inflación (IPCA/INPC), ajustados por factor logístico/regional y escala de compra.
3. **Puntuación por Z-Score Robusto:** En vez de usar media y desviación estándar (fácilmente distorsionadas por presupuestos fraudulentos inflados), se calcula la desviación respecto de la mediana (P̃_ref) utilizando la Desviación Absoluta Mediana (MAD):

```
MAD = mediana(|P_i − P̃_ref|)
Z_robusto = 0,6745 × (P_contratado − P̃_ref) / MAD
```

Si Z_robusto > 2,5, se dispara una alerta de sobreprecio moderado para revisión. Si Z_robusto > 3,5 o si P_contratado supera el percentil 95 del mercado regional ajustado por escala, se activa una **Alerta Crítica / Bloqueo Cautelar**.

### 4.2. Detección de Desviación de Finalidad (Traba Semántica de Partidas)

Para impedir que recursos de la merienda escolar, la salud o la asistencia social financien compras incompatibles, se aplica una doble verificación: (i) **Verificación Determinista**, en la cual cada cuenta vinculada posee una lista blanca (*allowlist*) de capítulos NCM y códigos CNAE compatibles — una compra vinculada al PNAE cuyo artículo facturado pertenezca a combustibles, muebles de lujo o electrónicos dispara un bloqueo inmediato; y (ii) **Verificación Semántica**, en la cual un clasificador supervisado estima la probabilidad de adherencia P(finalidad | texto del compromiso) cuando no hay NCM detallado en el portal.

### 4.3. Auditoría del Techo Constitucional y Desenmascaramiento de "Complementos Abusivos"

Para neutralizar maniobras que burlan el Art. 37, XI de la Constitución, el sistema consolida remuneración base, funciones comisionadas, gratificaciones, dietas, ayudas y pagos retroactivos por CPF. Como las partidas indemnizatorias legítimas son jurídicamente *eventuales* y *compensatorias*, se calcula el **Índice de Desnaturalización Indemnizatoria (IDI)** a partir de la frecuencia temporal (f_t), la universalidad en la carrera (u_c) y la proporción sobre el subsidio (r_s):

```
IDI = f_t × u_c × min(1, r_s / 0,20)
```

Si una partida rotulada como "indemnizatoria" o "eventual" se paga en más de 9 de los últimos 12 meses (f_t ≥ 0,75) a más del 80% de los miembros de un tribunal (u_c ≥ 0,80), el sistema clasifica la partida como **remuneración disfrazada**, señalando una violación material del techo constitucional y calculando el excedente exacto acumulado.

### 4.4. Análisis de Grafos para Carteles, Empresas Fantasma y Conflicto de Intereses

La base pública se modela como un grafo heterogéneo G = (V, E), donde los vértices V representan Órganos, Ordenadores de Gasto, Empresas (CNPJ), Socios (CPF), Direcciones, Contadores y Licitaciones, y las aristas E representan contratos, ofertas, vínculos societarios y transferencias. Algoritmos de detección de comunidades y *Graph Neural Networks* (GNN) identifican:

- **Coberturas y Rotación en Subastas:** Empresas con socios en común, misma dirección física, mismo contador u ofertas enviadas en ventanas de milisegundos alternando victorias entre sí.
- **Empresas Fantasma (Shell Companies):** CNPJ abierto hace menos de 90 días antes del pliego, capital social incompatible con el valor del contrato, cero empleados registrados (RAIS/CAGED) o CNAE recién alterado en vísperas de la licitación.
- **Nepotismo y Conflicto de Intereses:** Distancia mínima en el grafo (1 o 2 saltos) entre el ordenador de gasto o subastador y el cuadro societario de la empresa vencedora.

### 4.5. Análisis Forense Estadístico y Revisión de Pliegos por LLM

La **Ley de Benford** se aplica sobre grandes volúmenes de facturas, mediciones de obras y pagos parcelados para detectar valores inventados o manipulados por debajo de límites de aprobación. En paralelo, un **Auditor de Cláusulas Restrictivas** basado en LLM con recuperación normativa (jurisprudencia del TCU y Ley nº 14.133/2021) lee pliegos recién publicados y señala exigencias direccionadoras antes de la apertura de las propuestas.

### Cuadro-Resumen de los Vectores de Fraude y Mecanismos de Control

| Vector de Irregularidad | Método Principal de Detección | Fuentes de Datos Públicas | Acción Preventiva (Integrado) | Acción Ciudadana (Open-Source) |
|---|---|---|---|---|
| **Superación del Techo / Complementos Abusivos** | Consolidación por CPF + Índice de Desnaturalización Indemnizatoria (IDI) | Portales de los Tribunales, CNJ, Portal de la Transparencia | Traba de nómina por encima del techo sin decisión judicial válida | Informe público de excedentes y representación ante el CNJ/Ministerio Público |
| **Desviación de Finalidad (ej.: Merienda)** | Matriz determinista Partida × NCM/CNAE + Clasificador NLP | SIAFI, SICONFI, NF-e, PNCP, Portales Municipales | Bloqueo automático de compromiso/liquidación | Alerta de gravedad máxima con expediente para el Tribunal de Cuentas/Ministerio Público Federal |
| **Sobreprecio / Sobrefacturación** | Embeddings CATMAT + Z-Score Robusto (Mediana/MAD regional) | PNCP, Panel de Precios, BPS, SINAPI, NF-e | Retención cautelar para justificación de economicidad | Comparativo de mercado reproducible e impugnación del pliego |
| **Cartel / Empresa Fantasma** | Grafos heterogéneos (QSA, direcciones, ofertas) + GNN | Hacienda Federal (QSA), PNCP, Actas de Subasta, CAGED | Señalización de impedimento previo al subastador | Mapa visual de la red societaria y denuncia ante el CADE/Ministerio Público |
| **Fraccionamiento de Gasto** | Agregación determinista acumulada por subelemento y unidad gestora | Portales de Transparencia, PNCP | Bloqueo de nueva dispensa al alcanzar el techo legal | Lista consolidada de dispensas fraccionadas en el ejercicio |
| **Pliego Direccionado** | LLM Auditor + RAG sobre jurisprudencia del TCU y Ley 14.133/21 | Diarios Oficiales, PNCP | Revisión obligatoria por la asesoría jurídica | Borrador automático de solicitud de impugnación del pliego |

### 4.6. Plataforma Central de Licitaciones y API Única del Poder Ejecutivo

Como capa de plataforma sobre la cual operan los detectores de este artículo, se propone una **plataforma central de licitaciones, accedida por una API única y abierta, utilizada por todas las esferas del Poder Ejecutivo** — federal, estatal y municipal. La propuesta no sustituye en ley al Portal Nacional de Contrataciones Públicas (PNCP, Ley nº 14.133/2021): se construye sobre él, como la capa operativa unificada en la cual pliegos, propuestas, actas y contratos de todos los entes ejecutivos se publican, consultan y auditan en un solo lugar, y en la cual los motores de las Secciones 4.1 a 4.5 se conectan directamente.

De esa unificación se derivan cuatro efectos estructurales:

1. **Legibilidad ciudadana:** por medio de la plataforma y de la API, todo ciudadano podrá comprender hacia dónde están yendo los recursos públicos — cada compra de cada órgano, en lenguaje y formato accesibles, sin depender de cientos de portales incompatibles entre sí.
2. **Comparabilidad y delimitación del poder de los agentes públicos:** con todos los entes en la misma base, se vuelve fácil hacer comparaciones entre órganos, municipios y estados — cuánto paga cada uno por el mismo artículo, en qué condiciones y a quién compra. La comparación permanente delimita estructuralmente el poder discrecional de los agentes públicos: la desviación deja de ser invisible porque el parámetro normal está a un clic de distancia.
3. **Bloqueo preventivo de especificación por marca:** el propio sistema licitatorio impediría, ya en el momento de la publicación del pliego, la compra de computadoras — o de cualquier artículo — en la que se exigiera que solamente una marca pudiera participar. Las especificaciones pasan a justificarse exclusivamente por **características técnicas necesarias**, nunca por marca: un verificador determinista (extensión del Auditor de Cláusulas Restrictivas de la Sección 4.5) examina cada descripción de artículo y bloquea preventivamente textos que nombren una marca acompañada de restricción de exclusividad sin cláusula de equivalencia ("o equivalente").
4. **Búsqueda de la mejor oferta por características:** sobre la inmensa base de datos unificada, la propia plataforma busca las mejores ofertas conforme a las características técnicas necesarias de cada compra — especificaciones, desempeño, plazos y condiciones — y no por marca, presentando al comprador público y al ciudadano las mejores ofertas registradas en todo el país para esa necesidad.

## 5. Arquitectura del Software Ciudadano Open-Source

Para permitir que cualquier ciudadano audite el dinero público e implemente mejoras sin depender de infraestructura costosa en la nube, el software adopta cuatro pilares de ingeniería:

1. **Ejecución Local en Hardware Común (Local-First):** Uso de base analítica embebida (DuckDB sobre archivos Apache Parquet), permitiendo consultar millones de líneas de compromisos en segundos en una computadora portátil común con 8 GB de RAM, junto a modelos ligeros/cuantizados (ONNX Runtime / llama.cpp) sin costos obligatorios de API pagas.
2. **Arquitectura de Plugins Comunitarios ("Reglas como Código"):** Cada nueva hipótesis de fraude descubierta por contadores, abogados, periodistas o programadores puede escribirse como módulo aislado en Python/SQL y enviarse vía *Pull Request* en GitHub, exigiendo fundamentación legal, pruebas unitarias y documentación de limitaciones.
3. **Reproducibilidad Determinista:** Todo informe incluye el identificador exacto de la versión del código, los parámetros utilizados y el *hash* SHA-256 de los archivos oficiales descargados, permitiendo la verificación independiente por terceros.
4. **Conformidad con la LGPD y Ética:** Procesamiento estricto de datos de interés público (agentes públicos, personas jurídicas contratadas, socios en bases públicas y valores presupuestarios), enmascarando datos sensibles irrelevantes para la auditoría.

### 5.5. Espejo de Una Ciudad: la estrategia de escala municipal

La fiscalización ciudadana a escala nacional choca con un límite declarado por los propios proyectos que lo intentaron: la Operação Serenata de Amor afirma, en su documentación pública, que no opera en las esferas estatal y municipal "por limitaciones técnicas" derivadas de la falta de estandarización de los datos en esas esferas. El diagnóstico es confirmado desde el lado del control externo: una auditoría del TCE-RJ clasificó a **los 91 municipios de Río de Janeiro como "opacos"** en el índice ODI Cidades, sin que ninguno alcanzara el 10% del índice. Una plataforma nacional única, por tanto, nace derrotada por la heterogeneidad de las fuentes.

La estrategia de VIGIA-AI es la inversa: **escalar una ciudad a la vez**. El **Espejo de Una Ciudad** (*One-City Mirror Kit*) es un kit abierto y bifurcable que espeja **un único municipio de punta a punta** — (i) los actos del Diario Oficial, en el espíritu del proyecto Querido Diário; (ii) las licitaciones y contratos del municipio en el PNCP; y (iii) los gastos del Concejo Municipal — a partir de una configuración mínima de la ciudad (nombre, estado, código IBGE y las URL de las tres fuentes). Cada foto (snapshot) semanal se ingiere con hash SHA-256 por archivo y por registro, con el mismo estándar de reproducibilidad de la Sección 5, y los detectores deterministas del motor (restricción de marca, fraccionamiento, sobreprecio) corren sobre las licitaciones espejadas.

El producto central del kit es el **diff semanal — "qué cambió esta semana"**: pliegos nuevos, contratos nuevos, valores modificados, actos nuevos del Diario y gastos nuevos del Concejo, comparando dos fotos consecutivas y generados como página legible por el ciudadano y como informe JSON con hashes y parámetros. El trabajo determinista corre en GitHub Actions en el fork de cada ciudadano, sin servidor y sin costo. En lugar de una plataforma nacional que nadie logra alimentar, se tiene una **receta replicable**: cada ciudad espejada es un repositorio independiente, auditable y comparable — y la suma de los espejos produce, de abajo hacia arriba, la comparabilidad que delimita el poder discrecional de los agentes públicos (Sección 4.6). Cuando el portal de una ciudad es opaco, el espejo lo demuestra con fechas y hashes — evidencia que alimenta el Índice de Opacidad de Portales (Sección 6).

### 5.6. Cesta de referencia regionalizada: el Z-Score Robusto por macrorregión

La comparación nacional de precios (Sección 4.1) arrastra un sesgo geográfico: Brasil tiene costos logísticos estructuralmente distintos entre macrorregiones, de modo que una cesta nacional única yerra en ambos sentidos — condena como sobreprecio un precio justo en el Norte, donde el flete lo encarece todo, y deja pasar sobreprecios reales en el Sudeste, escondidos dentro de la dispersión nacional. La corrección es regionalizar la referencia: cada ítem pasa a tener una **cesta de cotizaciones por macrorregión** (N, NE, CO, SE, S), y el Z-Score Robusto del precio contratado se calcula contra la cesta **de su propia región**, con el puntaje nacional publicado al lado, en el mismo hallazgo, para que el revisor vea exactamente qué cambió la regionalización.

La regla es determinista y auditable: la cesta regional solo fundamenta el veredicto con un mínimo de 3 cotizaciones; por debajo de eso, el cálculo recae en la cesta nacional agrupada y el hallazgo registra expresamente la base utilizada (`national_fallback`) — nunca hay una sustitución silenciosa de referencia. El ejemplo sintético del repositorio muestra el efecto en ambos sentidos: una notebook a R$ 2.900 en el Sudeste es crítica contra la cesta del Sudeste (Z regional 4,05) e invisible contra la cesta nacional (Z 2,25, sin alerta), mientras que el arroz a R$ 33 en el Norte es un precio normal en su región. Como todo el motor, la cesta regionalizada se ejecuta localmente, sin red y sin costo, y cada informe lleva el hash del archivo de entrada, la versión del código y los parámetros.

### 5.7. Índice de Opacidad de Portales: nombrar los portales que no pueden auditarse

Todo detector de este artículo presupone datos legibles por máquina. Cuando un portal publica solo PDF escaneados, sin descarga masiva, sin API y sin actualización durante meses, la fiscalización fracasa antes de empezar — y ese fracaso es, en sí mismo, un hecho medible. El **Índice de Opacidad de Portales** puntúa una instantánea (snapshot) del portal en diez dimensiones verificables, cada una con un valor exacto de 10 puntos: datos legibles por máquina, descarga masiva, API abierta, búsqueda, archivo histórico, capa de texto en los documentos, canal publicado de solicitudes por la Ley de Acceso a la Información (LAI), diccionario de datos, licencia abierta declarada y actualidad de la última actualización (puntos completos hasta 30 días, mitad hasta 90, cero más allá). El puntaje se publica con la lista de dimensiones ausentes, para que cada portal sepa exactamente qué corregir y cualquier ciudadano pueda recalcular el índice a mano.

Las bandas son deliberadamente simples: 80 o más es **transparente**, de 50 a 79 **parcial**, de 25 a 49 **opaco** y por debajo de 25 **crítico** — un portal en la banda crítica no solo dificulta la auditoría, la impide, lo que es exactamente el incumplimiento de la Ley de Acceso a la Información que la Sección 6 anticipa. Una dimensión ausente de la instantánea cuenta como ausente del portal, nunca como presente: la opacidad no recibe el beneficio de la duda. Como todo el motor, el índice se ejecuta localmente y de forma determinista sobre instantáneas — incluidas las producidas por el Espejo de Una Ciudad (Sección 5.5) — y las instantáneas incluidas en el repositorio son sintéticas y ficticias, cubriendo las cuatro bandas (100, 65, 35 y 20 puntos).

### 5.8. Matriz de compatibilidad Rubro x NCM/CNAE: el bloqueo contra la desviación de finalidad

El dinero etiquetado solo puede comprar lo que su finalidad permite — y esa pregunta tiene una respuesta determinística cuando la compra trae los códigos que ya debería traer. La **Matriz de Compatibilidad Rubro x NCM/CNAE** cruza cada compra vinculada con la lista blanca (*allowlist*) de su programa — capítulos NCM del ítem facturado y divisiones CNAE del proveedor — para los tres programas nombrados en este artículo: **PNAE** (alimentación escolar: alimentos, agricultura y comercio de alimentos), **FUNDEB** (educación básica: libros, papel, material escolar y mobiliario) y **SUS** (salud: medicamentos, instrumentos médicos y servicios de salud). La verificación es doble, como anticipa la discusión sobre fondos etiquetados: cuando ambos códigos están presentes, la compra solo es compatible si **ambos** están en la lista — un código que coincide nunca lava al otro; el diésel facturado a la merienda escolar es incompatible aun comprado a un minorista de alimentos.

Los casos límite se declaran, nunca se disfrazan: con un solo código, el veredicto reposa solo en él y el otro campo registra la ausencia; sin ningún código, el veredicto es **no verificable** — no es compatible, ni se lo acusa de incompatible, es un dato que faltó y que el portal debería haber publicado. La matriz incluida en el repositorio es **sintética y demostrativa**: implementa la estructura y la regla, con un ejemplo ficticio que cubre compras compatibles, incompatibles y no verificables en los tres programas; cada implantación sustituye las listas por las allowlists vigentes de sus programas y registra esa procedencia en el informe. Como todo el motor, la matriz se ejecuta localmente, sin red y sin costo, y cada informe lleva el hash del archivo de entrada, la versión del código y los parámetros.

### 5.9. Constructor local de grafos societarios: ofertas de cobertura y empresas fantasma

Los carteles y las empresas fantasma son hechos relacionales, invisibles a las verificaciones fila por fila: el mismo socio detrás de dos licitantes "competidores", la misma dirección, la empresa asociada que licita subasta tras subasta y nunca gana, la firma fundada el semestre pasado que ya se llevó un contrato de dieciocho veces su capital social. El **constructor local de grafos societarios** modela los registros de ofertas como un grafo heterogéneo al estilo QSA — empresas, socios, direcciones y licitaciones como nodos; sociedad, ubicación, oferta y victoria como aristas — construido enteramente en la máquina del ciudadano, sin red y sin modelo externo, y aplica heurísticas determinísticas sobre ese grafo. Cada empresa recibe señales por presencia, con pesos publicados que suman 100: socio compartido (25), dirección compartida (15), oferta de cobertura (30 — un par que se encuentra en al menos dos licitaciones en las que un lado ganó todas las licitaciones compartidas y el otro no ganó ninguna), ganadora joven (15 — victoria hasta 12 meses después de la fundación) y capital escaso (15 — total ganado por encima de diez veces el capital social). Puntajes de 50 o más son **críticos**, de 25 o más, **alerta**.

Ambos lados del par de cobertura llevan la señal — el ganador habitual como beneficiario y el perdedor habitual como cobertura — porque el patrón, y no la atribución de roles, es lo que muestran los datos. Una señal es un **indicio cualificado, nunca una prueba** de cartel o de empresa fantasma: los grupos legítimos comparten socios y direcciones, y una firma joven puede ser simplemente eficiente. El ejemplo del repositorio es **sintético y ficticio**, y cubre un par de cobertura vinculado crítico, una ganadora joven de capital escaso en alerta y una empresa independiente limpia; una implantación alimenta el constructor con registros reales de QSA y PNCP y registra esa procedencia en su informe. Como todo el motor, cada informe lleva el hash del archivo de entrada, la versión del código y los parámetros.

### 5.10. Prototipo de estandarización semántica: embeddings locales para CATMAT/NCM

Toda comparación de precios de este artículo presupone que descripciones redactadas de formas distintas para el mismo artículo puedan reconocerse como el mismo artículo. El **prototipo de estandarización semántica** realiza esa asignación localmente: la descripción libre de un artículo de licitación se convierte en un vector denso — en este prototipo, un *embedding por hashing* determinístico sobre unigramas de palabras y trigramas de caracteres, calculado solo con la biblioteca estándar, sin modelo externo, sin red y sin descargas — y se compara por similitud de coseno con la entrada más cercana de un catálogo estandarizado que lleva código CATMAT/CATSER, unidad de medida y capítulo NCM. La misma descripción siempre genera el mismo vector, en cualquier máquina, de modo que una asignación es reproducible bit a bit; una implantación en producción puede cambiar el codificador por un modelo de lenguaje entrenado detrás de la misma interfaz. Junto al código, el prototipo extrae la primera medida explícita del texto (cantidad y unidad, con masa/volumen preferidos frente al embalaje, y códigos de modelo como "S10" nunca leídos como cantidades).

Las reglas de honestidad son el centro del prototipo: una similitud igual o superior a 0,45 **estandariza** la descripción; entre 0,25 y 0,45, la mejor entrada se publica solo como **candidata para revisión humana**, nunca como correspondencia; por debajo de 0,25, la descripción queda **sin correspondencia y no recibe código alguno** — una semejanza débil nunca se disfraza de estandarización. La similitud de la segunda clasificada y el margen se publican en cada hallazgo, para que el revisor vea cuándo compiten dos entradas. El catálogo incluido en el repositorio es **sintético y ficticio** (códigos de demostración con prefijo `SYN-`, no las tablas oficiales CATMAT/CATSER), con un ejemplo que cubre descripciones estandarizadas, en revisión y sin correspondencia; cada implantación lo sustituye por las tablas oficiales vigentes y registra esa procedencia en su informe. Como todo el motor, cada informe lleva el hash del archivo de entrada, la versión del código y los parámetros.

### 5.11. Interfaz web local y generador de expedientes y borradores de representación

Detectar no basta: el ciudadano no técnico necesita convertir informes en acción. La **interfaz web local** es una página única y autocontenida (CSS/JS integrados, ningún recurso externo, ninguna llamada de red) que se ejecuta por completo en el navegador del propio dispositivo: el ciudadano elige los archivos JSON de informes de los detectores, ve el resumen — hallazgos y señalados por detector — y genera el expediente allí mismo; ningún archivo sale del dispositivo y no interviene servidor alguno, salvo el servidor local opcional que entrega esa misma página solo en `127.0.0.1`. El **generador de expedientes** consolida uno o más informes en un documento técnico determinístico — los mismos informes, en el mismo orden, producen el mismo documento, sin marcas de tiempo: resumen por informe, los hallazgos señalados en texto íntegro y un anexo de reproducibilidad con el SHA-256 de cada entrada, la versión del código y los parámetros de cada detector. La regla de señalización es explícita y única para todos los detectores: vale el booleano del propio hallazgo cuando existe (`flagged`, `flag`, `disguised_remuneration`); en su defecto, valen los niveles de alerta/crítico/incompatible/opaco o el exceso positivo sobre el límite — y el candidato semántico en revisión **no** se señala, porque una solicitud de revisión humana no es un indicio.

El **borrador de representación** se genera sobre los mismos hallazgos señalados, con el fundamento de la legitimación ciudadana (Constitución Federal, art. 5, XXXIV, "a", y art. 74, § 2º) y solicitudes de investigación, corrección y notificación — pero es, por construcción, solo un **borrador**: destinatario, representante y firma son campos en blanco, el documento declara en destaque que no fue enviado a ningún órgano, y nada en este proyecto presenta, envía ni firma cosa alguna por nadie. Revisar, completar, firmar y presentar son actos del propio ciudadano, fuera del software — la misma frontera que separa el indicio de la prueba separa el borrador de la representación. Como todo el motor, el generador se ejecuta localmente, sin red y sin costo, y los ejemplos del repositorio son sintéticos.

## 6. Limitaciones, Riesgos y Salvaguardas

- **Falsos Positivos y Debido Proceso Legal:** Una anomalía estadística es un **indicio cualificado**, nunca una condena automática. En el modo preventivo, el bloqueo tiene naturaleza estrictamente *cautelar*, exigiendo revisión humana motivada en plazo corto y preservando servicios esenciales como emergencias hospitalarias.
- **Opacidad en el Origen (Datos Sucios):** Como muchos órganos aún publican PDF escaneados sin patrón, el proyecto incluye un **Índice de Opacidad de Portales**, exponiendo públicamente qué entes incumplen la Ley de Acceso a la Información.
- **Riesgo de Captura del Algoritmo:** La licencia libre (AGPLv3), sumada a auditorías comunitarias públicas y a la ausencia de control estatal sobre el repositorio, impide que el código sea manipulado para "cegar" alertas contra grupos específicos.

## 7. Consideraciones Finales y Hoja de Ruta

La fiscalización continua por Inteligencia Artificial desplaza el control del gasto público de la confianza ciega a la **verificación matemática permanente**. Al unir reglas jurídicas deterministas, estadística resistente a la manipulación y ejecución abierta en manos de los ciudadanos, el costo de defraudar al erario se vuelve prohibitivo.

- **Fase 1 (MVP):** Conectores para PNCP, Portal de la Transparencia Federal y QSA; motor determinista de fraccionamiento y sobreprecio simple vía DuckDB.
- **Fase 2 (Inteligencia Antifraude):** Estandarización semántica CATMAT/NCM por embeddings, Z-Score Robusto regionalizado y constructor local de grafos societarios.
- **Fase 3 (Techo Constitucional y Desviación de Finalidad):** Colectores de nóminas de tribunales/entes estatales, cálculo del IDI y matriz de compatibilidad de partidas vinculadas (PNAE/FUNDEB/SUS).
- **Fase 4 (Acción Cívica):** Interfaz web local amigable para ciudadanos no técnicos y generador automatizado de expedientes técnicos y borradores de representación ante los órganos de control.

---

# Parte II — Manifiesto

El Manifiesto VIGIA-AI está publicado por separado en [MANIFESTO.es.md](../MANIFESTO.es.md) (también en [inglés](../MANIFESTO.md) y [portugués](../MANIFESTO.pt-BR.md)) y reproducido al final de las páginas del sitio en las tres lenguas.
