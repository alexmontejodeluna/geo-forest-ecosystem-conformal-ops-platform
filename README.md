# Geo Forest Ecosystem Conformal Ops Platform

[![Tests](https://github.com/alexmontejodeluna/geo-forest-ecosystem-conformal-ops-platform/actions/workflows/tests.yml/badge.svg)](https://github.com/alexmontejodeluna/geo-forest-ecosystem-conformal-ops-platform/actions/workflows/tests.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.11 | 3.12](https://img.shields.io/badge/Python-3.11%20%7C%203.12-3776AB.svg)](pyproject.toml)
[![Dataset: UCI #31](https://img.shields.io/badge/Dataset-UCI%20%2331%20(581k%20real%20GIS%20cells)-0D9488.svg)](https://archive.ics.uci.edu/dataset/31/covertype)

Geospatial detection of **vulnerable non-dominant forest ecosystems**, **spatial-transfer degradation auditing (`Leave-Wilderness-Out`)**, **class-conditional Mondrian conformal prediction (`95%`) with 7-species coverage checks**, **territorial equity across Colorado Wilderness Areas**, and **illustrative `25:1` EU Nature Restoration monitoring economics** built on **581,012 real USFS `30m×30m` GIS cells** (`UCI #31 Covertype`, **0 synthetic rows**).

- **Live interactive offline Studio (ES, 7 tabs):** https://alexmontejodeluna.github.io/geo-forest-ecosystem-conformal-ops-platform/
- **Author:** Alejandro Montejo de Luna
- **16h Spanish Teaching Guide:** [docs/guia_docente_16h.md](docs/guia_docente_16h.md)
- **Medallion GIS Architecture:** [docs/arquitectura_medallion_gis.md](docs/arquitectura_medallion_gis.md)
- **Geospatial AI Rubric:** [docs/rubrica_gis_ia.md](docs/rubrica_gis_ia.md)
- **EU Nature Restoration Governance Dossier:** [results/biodiversity_gis_governance_dossier.md](results/biodiversity_gis_governance_dossier.md)

> **Honest Scope & Caveats:**
> - All **581,012** `30m×30m` cartographic cells (`4` Colorado Wilderness Areas, `40` soil types, `7` real forest-cover species) come directly from **UCI #31 Covertype** (`DOI: 10.24432/C50K5N`, CC BY 4.0); **0 synthetic rows** are injected.
> - Monitoring costs (`FP = €18` field/satellite inspection, `FN = €450` missed rare-ecosystem degradation [`25:1`, Bayes `p* = 0.0385`], `HITL = €4` drone screen at `80%` catch / `20%` FP confirmation) are **illustrative teaching parameters**, not official public budgets.
> - The raw `11.3 MB` UCI zip archive and rebuilt SQLite warehouse are excluded from Git (`.gitignore`); `geo-ai run` downloads the archive automatically and verifies its SHA-256 (`89a975c2457cd48e824238ae43c5a3cb762e42c4b4078d9b44a4514055105f6d`).

---

## Key Verified Findings (`results/metrics.json`, `0` synthetic rows)

1. **Non-linear GIS physics beats linear models dramatically — and `water_table_elev` ranks #1:**
   - On the stratified in-domain holdout (`116,202` cells, `14.78%` rare ecosystems), **`topo_physics_18feat_gbt_platt`** hits **`0.9462` ROC / `0.8262` PR / `0.0063` ECE** (`PAVA: 0.9464 / 0.8271 / 0.0023 ECE`), crushing linear `IRLS` (`0.7798` ROC / `0.6757` PR) and `Elevation` alone (`0.7497` ROC).
   - **4-fold stratified CV** (`120,000`-cell deterministic subsample): **`GBT 0.9449 ± 0.0009` ROC / `0.8240` PR** vs `IRLS 0.7748 ± 0.0064` / `0.6723`.
   - **Global permutation importance (`n=15,000`):** engineered **`water_table_elev = Elevation − Vertical_Distance_To_Hydrology`** ranks **`#1` (`0.10973` ROC drop)**, ahead of raw `Elevation` (`0.08488`).
2. **Real `Leave-Wilderness-Out` spatial collapse (`Rawah + Comanche Peak → Neota / Cache la Poudre`):**
   - Training strictly on `WA1+WA3` (`514,160` cells, source ROC `0.9209` / PR `0.6498`) and testing on unseen **`WA2 Neota`** (`28,884` cells, `7.71%` rare) drops ROC to **`0.8847` (`−0.0362`)** and PR to **`0.2427`** (`ECE 0.1071 → 0.0719` with `1,000`-cell local Platt, `−32.9%`).
   - Testing on unseen **`WA4 Cache la Poudre`** (`35,968` cells, **`91.81%`** rare ecosystems vs `3.41%` in Rawah!) collapses ROC to **`0.6571` (`−0.2638`)** while jumping ECE to **`0.1897`** — local Platt slashes ECE **`−97.6%` (`0.1897 → 0.0046`)**.
   - *Honest finding:* adding the `40` soil-type one-hots (`58 +Soils`) actually generalized slightly **better** than `18` physics alone on both unseen wildernesses (`Neota 0.9005 vs 0.8847`, `Cache la Poudre 0.6700 vs 0.6571`) despite `1` and `4` unseen soil types respectively!
3. **Mondrian Conformal (`95%`) restores `y=1` coverage — yet hides an `Aspen` blind spot (`74.46%`):**
   - Marginal Split Conformal (`α=0.05`) covers `98.96%` of dominant conifers (`y=0`) vs only **`71.99%`** of rare ecosystems (`y=1`, `5.30%` HITL).
   - **Mondrian** restores **`95.00%` (`y=0`) / `94.97%` (`y=1`)** (`22.43%` HITL, `0.00%` empty sets).
   - **Per-species audit exposes within-class heterogeneity:** `Cottonwood/Willow` hits `100.0%`, `Ponderosa Pine` `99.99%`, `Douglas-fir` `99.20%`, `Spruce/Fir` `95.33%`, `Lodgepole Pine` `94.76%`, `Krummholz` `91.24%` — but **`Aspen` (`Cover_Type 5`) drops to `74.46%` coverage (`58.94%` HITL)**.
4. **Illustrative `25:1` forestry monitoring & territorial equity (`WA1–WA4`):**
   - Default `0.50` threshold misses `5,937` rare cells (`€2.72M`, `65.43%` catch). Bayes-optimal **`GBT` (`p*=0.0385`)** drops illustrative cost to **`€873,378` (`95.64%` catch, `−88.70%` vs `€7.73M` no monitoring)**; **`Mondrian + drone HITL`** reaches **`€997,287` (`90.64%` catch, `22.43%` drone screens)**.
   - Under global Bayes thresholding, `Cache la Poudre` suffers **`100.0%` FPR** (`ΔFPR = 74.14 pp FAIL`). **`Equal-FPR`** calibration lowers `ΔFPR` to **`2.59 pp` (`PASS`)** while retaining `91.90%` recall in `Cache la Poudre` (`100.0%` in `Neota`, `93.34%` in `Comanche Peak`, `86.34%` in `Rawah`).

---

## Visual Summary (180 dpi × 4 Panels Each)

![Species Distribution, Benchmark & Illustrative 25:1 Cost](assets/geo_forest_leakage_and_cost.png)

![Calibration, Mondrian Conformal 95%, Spatial Transfer & 7-Species Coverage](assets/geo_conformal_and_spatial_shift.png)

![Territorial Equity, Elevation Bands & GIS Explainability](assets/geo_equity_and_explain.png)

---

## Benchmark Summary (In-Domain Test: `116,202` cells, `17,174` rare)

| Model | ROC-AUC | PR-AUC | Brier | ECE | TPR | FPR | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|
| `elevation_only_baseline` | 0.7497 | 0.6779 | 0.0813 | 0.0470 | 40.86% | 0.30% | 0.5731 |
| `topo_10raw_irls` | 0.7720 | 0.6757 | 0.0790 | 0.0386 | 43.55% | 0.94% | 0.5847 |
| `topo_physics_18feat_irls` (`IRLS + Platt`) | 0.7798 | 0.6757 | 0.0784 | 0.0359 | 43.74% | 1.00% | 0.5852 |
| `topo_physics_18feat_gbt_raw` | 0.9462 | 0.8262 | 0.0556 | 0.0199 | 58.09% | 1.38% | 0.6996 |
| **`topo_physics_18feat_gbt_platt`** | **0.9462** | **0.8262** | **0.0550** | **0.0063** | 65.43% | 2.60% | 0.7254 |
| `topo_physics_18feat_gbt_pava` | 0.9464 | 0.8271 | 0.0544 | **0.0023** | 61.73% | 1.92% | 0.7145 |
| `full_soil58_gbt_platt` (`18 + 40 soils`) | **0.9492** | **0.8337** | **0.0540** | 0.0082 | 65.85% | 2.59% | **0.7286** |

### Real Rare-Ecosystem Case (`test_row_index=36`, `Krummholz`, `Comanche Peak`)

- `GBT+Platt P = 70.52%` vs linear `IRLS P = 1.47%` (`intercept = -2.5976`) — a vivid real example of non-linear alpine ecology (`Elevation = 3,801 m`, `water_table_elev = 3,409 m`) that a linear hyperplane misses!
- Top additive log-odds terms (`IRLS`): `water_table_elev (-1.9017)`, `Horizontal_Distance_To_Roadways (-0.9584)`, `Horizontal_Distance_To_Hydrology (-0.8279)`, `Elevation (+0.7055)`, `euclid_dist_hydro (+0.6367)`, `road_fire_ratio (+0.5102)`.

---

## Architecture & Quickstart

- **Medallion GIS SQLite Warehouse** (`bronze_gis_cells` `581,012` → `silver_gis_audit` → `gold_split_summary`) with **`8/8` SQL assertions PASS** (mutex one-hot checks, `55,143` `vd_hydro < 0`, `1,338` `hs_3pm == 0`, zero LWO wilderness overlap).
- **Pure-NumPy ML Stack:** `SignedLogRobustScaler`, damped Armijo `IRLSLogisticRegression`, histogram-binned `uint8` `FastBinnedGBTClassifier`, clamped `PlattCalibrator`, `IsotonicPAVACalibrator`, and `SplitConformalClassifier`.
- **SHA-256 Append-Only Ledger (`results/audit_ledger.sqlite`):** `72` chained events (`valid=True`, `head_hash: b159707fd23f100800914c55596395ec5ec44fd46230e431d333dfb5012cb13a`).
- **15-Endpoint FastAPI + Docker + 8-Command CLI (`geo-ai`) + CI (`20/20` pytest, Python 3.11/3.12) + 7-tab offline Studio.**

```bash
python -m pip install -r requirements.txt
python -m pip install --no-deps -e .
geo-ai run             # downloads UCI #31 (~11.3 MB), runs full pipeline (~151s)
geo-ai verify-saved    # verifies 581,012 cells, 8 SQL assertions, 3 charts, Studio & ledger
geo-ai score examples/sample_rare_ecosystem_cell.json
python -m pytest -v
uvicorn geo_forest_ai.api.app:app --reload
```

---

## Citation & License

- **Dataset:** Blackard, J. A., & Dean, D. J. (1998). *Covertype*, UCI Machine Learning Repository (`#31`, `DOI: 10.24432/C50K5N`, CC BY 4.0).
- **Code & Documentation:** MIT License — © **Alejandro Montejo de Luna**.
