# Dossier de Gobernanza GIS, Biodiversidad y Restauración (Reglamento UE 2024/1991)

- **Plataforma:** `geo-forest-ecosystem-conformal-ops-platform` v1.0.0
- **Autor:** Alejandro Montejo de Luna
- **Dataset real:** UCI #31 Covertype (`DOI: 10.24432/C50K5N`, **581,012** celdas reales `30m×30m`, **0 filas sintéticas**)
- **SHA-256 verificado:** `89a975c2457cd48e824238ae43c5a3cb762e42c4b4078d9b44a4514055105f6d`
- **Ledger criptográfico:** `72` eventos SHA-256 (`valid=True`)

## 1. Benchmark in-domain (test estratificado: `116,203` celdas)

| Modelo | ROC-AUC | PR-AUC | Brier | ECE |
|---|---:|---:|---:|---:|
| `Elevation` solo | 0.7497 | 0.6779 | 0.0813 | 0.0470 |
| 10 GIS continuas (IRLS) | 0.7720 | 0.6757 | 0.0790 | 0.0386 |
| 18 Física GIS (IRLS + Platt) | 0.7798 | 0.6757 | 0.0784 | 0.0359 |
| **18 Física GIS (GBT + Platt)** | **0.9462** | **0.8262** | **0.0550** | **0.0063** |
| 58 Física + Suelos (GBT + Platt) | 0.9492 | 0.8337 | 0.0540 | 0.0082 |

## 2. Transferencia espacial (`Leave-Wilderness-Out`: `WA1+WA3 → WA2 Neota / WA4 Cache la Poudre`)

- **Física 18 (GBT):** caída ROC en `Neota` **`−0.0362`** · en `Cache la Poudre` **`−0.2638`**.
- **Física + 40 Suelos (GBT):** caída ROC en `Neota` **`−0.0268`** · en `Cache la Poudre` **`−0.2573`**.

## 3. Garantías conformales (α = 0.05, objetivo 95%)

- **Marginal:** `y=0` `98.96%`, `y=1` `71.99%`, HITL `5.30%`.
- **Mondrian:** `y=0` `95.00%`, `y=1` `94.97%`, HITL `22.43%`.

## 4. Simulación ilustrativa `25:1` y equidad territorial

> *Tarifas de monitorización forestal ilustrativas (no constituyen presupuesto público oficial): FP inspecc. campo/satélite €18, FN pérdida hábitat €450 (ratio 25:1, Bayes p*=0.0385), HITL dron €4 (80% captura / 20% confirmación FP).*

- Equidad por Área Silvestre (`WA1..WA4`): `ΔFPR = 74.14 pp` (`FAIL`) → Equal-FPR `2.59 pp` (`PASS`).
