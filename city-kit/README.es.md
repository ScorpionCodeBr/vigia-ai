# Espejo de Una Ciudad — la receta (kit bifurcable)

> Leer en otro idioma: [Português](README.pt-BR.md) · [English](README.md)

La Operação Serenata de Amor declara, con sus propias palabras, que no puede escalar a estados y municipios por falta de estandarización de los datos en esas esferas. Y el TCE-RJ clasificó a **los 91 municipios de Río de Janeiro como "opacos"** en el índice ODI Cidades. La respuesta de VIGIA-AI no es una plataforma nacional: es **escalar una ciudad a la vez**, con una receta replicable que cualquier ciudadano puede bifurcar (fork) para su ciudad. Este kit es esa receta.

## Qué hace el kit

Espeja **un** municipio de punta a punta — Diario Oficial, licitaciones del PNCP y gastos del Concejo Municipal — y, cada semana, produce la página **"Qué cambió esta semana"**: pliegos nuevos, contratos nuevos, valores modificados, actos nuevos del Diario y gastos nuevos del Concejo, comparando dos fotos (snapshots). Sobre las licitaciones espejadas corren los detectores de VIGIA-AI (restricción de marca, fraccionamiento, sobreprecio). Cada archivo y cada registro tienen hash SHA-256: el informe es reproducible por cualquier tercero.

## Paso a paso

1. **Haga un fork** de este repositorio (o copie las carpetas `src/`, `city-kit/` y `examples/city/`).
2. **Configure su ciudad:** copie `city.config.example.json` a `city.config.json` en la raíz de su fork y complete nombre, estado (UF) y código IBGE (7 dígitos), además de las URL de las tres fuentes.
3. **Dónde obtener cada fuente:**
   - **Diario Oficial:** el portal de actos oficiales del municipio; muchos municipios brasileños ya son recolectados por el proyecto Querido Diário (Open Knowledge Brasil) — exporte los actos de su ciudad en JSON o CSV, un registro por acto, siempre con un campo `id` único.
   - **Licitaciones (PNCP):** el Portal Nacional de Contrataciones Públicas (pncp.gov.br) reúne la contratación de la Ley n.º 14.133/2021; exporte las licitaciones y contratos de su municipio (filtro por ente/IBGE) en CSV o JSON, un registro por ítem, con `id` único. Campos que activan más detectores: `description`, `ug`, `subelemento`, `fiscal_year`, `amount`, `category`, `price`, `reference_prices`.
   - **Concejo Municipal:** el portal de transparencia del Concejo; exporte los gastos en CSV o JSON, un registro por gasto, con `id` único.
4. **Guarde las fotos por fecha:** `snapshots/<AAAA-MM-DD>/gazette.json`, `procurement.csv`, `council.csv` (JSON o CSV; puede empezar con una sola fuente).
5. **Ejecute el diff semanal localmente:**
   ```bash
   PYTHONPATH=src python3 -m vigia_ai city-mirror \
     --config city.config.json \
     --snapshot-a snapshots/2026-01-05 --snapshot-b snapshots/2026-01-12 \
     -o reports/2026-01-12.json --markdown reports/2026-01-12.md --lang es
   ```
6. **Automatice con GitHub Actions:** copie el `weekly-city-mirror.yml` de este kit a `.github/workflows/` de su fork. El trabajo determinista corre en la Action, cada semana, y confirma (commit) la página y el informe JSON — sin servidor y sin costo.
7. **Publique la página de su ciudad:** active GitHub Pages en su fork y publique los informes de `reports/` (o sirva el Markdown donde prefiera). La página semanal es la pieza que el ciudadano lee — y puede convertirse en representación ante el tribunal de cuentas / ministerio público con los hashes como rastro de evidencia.

## Ejemplo completo

`examples/city/` trae una ciudad **sintética y ficticia** con dos fotos separadas por una semana. Ejecute el paso 5 contra ella para ver el diff real: 4 registros nuevos, 1 eliminado, 2 modificados — incluido un pliego con restricción de marca señalado por el detector.

## Límites honestos

Una alerta es un **indicio calificado**, nunca una condena. El kit espeja lo que las fuentes publican: si el portal de su ciudad es opaco (PDF escaneados, sin datos abiertos), el espejo muestra exactamente eso — y esa opacidad, documentada con hashes y fechas, ya es evidencia útil (véase el Índice de Opacidad, sub-hito E2 de la hoja de ruta).
