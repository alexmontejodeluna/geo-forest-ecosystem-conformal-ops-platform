# Rúbrica de evaluación: IA Geoespacial, ESG y Rigor Espacial (10 puntos)

| Criterio | Peso | Insuficiente (0–49%) | Aceptable (50–79%) | Excelente (80–100%) |
|---|---:|---|---|---|
| **Calidad GIS y física** | 2.0 | Carga cruda sin revisar one-hot ni sombras. | Valida tipos y rangos básicos. | `8/8` aserciones SQL, flags `hs_3pm=0` / `vd_hydro<0` y `8` variables físicas justificadas. |
| **Validación espacial (`LWO`)** | 2.0 | Solo split aleatorio (`99%` aparente). | Menciona autocorrelación sin medirla. | Transferencia real `WA1+WA3 → WA2/WA4` comparando física `18` vs `58` con suelos y recalibración local. |
| **Conformal y calibración** | 2.0 | Reporta solo accuracy/ROC y umbral `0.50`. | Añade Brier/ECE y un gráfico. | Platt/PAVA en bins uniformes + Mondrian `95%` desglosado en las `7` especies reales. |
| **Coste `25:1` y equidad territorial** | 2.0 | Sin análisis de coste ni territorio. | Matriz de coste básica sin desglose. | Óptimo Bayes (`0.0385`), dron HITL ilustrativo etiquetado y auditoría `WA1–WA4` + altitud con `Equal-FPR`. |
| **Reproducibilidad y API** | 2.0 | Script suelto sin tests. | `pytest` básico. | CLI (`verify-saved`), FastAPI Docker (15 endpoints), CI 3.11/3.12, ledger SHA-256 y Studio 7 pestañas. |
