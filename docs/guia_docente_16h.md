# Guía docente (16 h): IA Geoespacial, Transferencia Espacial y Conformal ESG

- **Autor:** Alejandro Montejo de Luna
- **Nivel:** FP Superior en IA y Big Data (Módulos 5072/5074/5075), Máster en Ciencia de Datos y programas ejecutivos ESG / sostenibilidad.
- **Dataset real:** UCI #31 Covertype (`581,012` celdas reales USFS `30m×30m`, `DOI: 10.24432/C50K5N`, `0` filas sintéticas).

## Distribución en 4 bloques (16 horas)

1. **Bloque 1 (4 h) — Auditoría Medallion GIS y física topográfica:**
   - Cargar las `581,012` celdas en `bronze_gis_cells` y verificar exclusividad mutua en one-hot de áreas silvestres (`4`) y suelos (`40`).
   - Detectar anomalías físicas reales (`vd_hydro < 0`, `hs_3pm == 0` por sombra de montaña) y diseñar `8` variables físicas (`euclid_dist_hydro`, `aspect_sin/cos`, `water_table_elev`, etc.).
2. **Bloque 2 (4 h) — El espejismo de la autocorrelación espacial (`Leave-Wilderness-Out`):**
   - Comparar split estratificado aleatorio (`116,203` celdas test) frente a transferencia ciega `Rawah + Comanche Peak → Neota / Cache la Poudre`.
   - Comprobar si memorizar `40` tipos de suelo one-hot mejora el split aleatorio pero se degrada en áreas no vistas.
3. **Bloque 3 (4 h) — Calibración, Conformal Mondrian (95%) y cobertura por especie:**
   - Inspeccionar curvas de fiabilidad (`bins uniformes`) para `GBT bruto`, `Platt` y `PAVA`.
   - Evaluar cobertura Marginal vs Mondrian por clase (`y=0` dominante / `y=1` raro) y desglosarla en las `7` especies reales.
4. **Bloque 4 (4 h) — Economía ilustrativa `25:1`, equidad territorial y ledger SHA-256:**
   - Simular políticas de monitorización (`€18 FP / €450 FN`, dron HITL `€4`, parámetros ilustrativos) frente al umbral `0.50`.
   - Auditar `ΔFPR` en `4` Áreas Silvestres y `4` bandas de altitud, aplicar `Equal-FPR` y verificar `geo-ai verify-saved`.
