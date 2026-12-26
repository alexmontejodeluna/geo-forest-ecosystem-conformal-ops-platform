"""Generate Spanish ESG & biodiversity GIS governance dossier."""

from __future__ import annotations

from pathlib import Path
from typing import Any


def write_dossier(metrics: dict[str, Any], out_path: Path) -> None:
    ds = metrics["dataset"]
    bm = metrics["benchmark"]
    m = bm["models"]
    sp = bm["spatial_shift_lwo"]
    cf = bm["conformal"]
    ec = metrics["economics"]
    eq = metrics["equity"]
    led = metrics["ledger"]

    lines = [
        "# Dossier de Gobernanza GIS, Biodiversidad y Restauración (Reglamento UE 2024/1991)",
        "",
        f"- **Plataforma:** `{metrics['platform']}` v{metrics['version']}",
        f"- **Autor:** {metrics['author']}",
        f"- **Dataset real:** {metrics['dataset_name']} (`DOI: {metrics['dataset_doi']}`, **{ds['bronze_total_cells']:,}** celdas reales `30m×30m`, **0 filas sintéticas**)",
        f"- **SHA-256 verificado:** `{ds['zip_sha256']}`",
        f"- **Ledger criptográfico:** `{led['rows']}` eventos SHA-256 (`valid={led['valid']}`)",
        "",
        "## 1. Benchmark in-domain (test estratificado: `116,203` celdas)",
        "",
        "| Modelo | ROC-AUC | PR-AUC | Brier | ECE |",
        "|---|---:|---:|---:|---:|",
        f"| `Elevation` solo | {m['elevation_only_baseline']['roc_auc']:.4f} | {m['elevation_only_baseline']['pr_auc']:.4f} | {m['elevation_only_baseline']['brier']:.4f} | {m['elevation_only_baseline']['ece']:.4f} |",
        f"| 10 GIS continuas (IRLS) | {m['topo_10raw_irls']['roc_auc']:.4f} | {m['topo_10raw_irls']['pr_auc']:.4f} | {m['topo_10raw_irls']['brier']:.4f} | {m['topo_10raw_irls']['ece']:.4f} |",
        f"| 18 Física GIS (IRLS + Platt) | {m['topo_physics_18feat_irls']['roc_auc']:.4f} | {m['topo_physics_18feat_irls']['pr_auc']:.4f} | {m['topo_physics_18feat_irls']['brier']:.4f} | {m['topo_physics_18feat_irls']['ece']:.4f} |",
        f"| **18 Física GIS (GBT + Platt)** | **{m['topo_physics_18feat_gbt_platt']['roc_auc']:.4f}** | **{m['topo_physics_18feat_gbt_platt']['pr_auc']:.4f}** | **{m['topo_physics_18feat_gbt_platt']['brier']:.4f}** | **{m['topo_physics_18feat_gbt_platt']['ece']:.4f}** |",
        f"| 58 Física + Suelos (GBT + Platt) | {m['full_soil58_gbt_platt']['roc_auc']:.4f} | {m['full_soil58_gbt_platt']['pr_auc']:.4f} | {m['full_soil58_gbt_platt']['brier']:.4f} | {m['full_soil58_gbt_platt']['ece']:.4f} |",
        "",
        "## 2. Transferencia espacial (`Leave-Wilderness-Out`: `WA1+WA3 → WA2 Neota / WA4 Cache la Poudre`)",
        "",
        f"- **Física 18 (GBT):** caída ROC en `Neota` **`−{sp['spatial_roc_drop_wa2_phys18']:.4f}`** · en `Cache la Poudre` **`−{sp['spatial_roc_drop_wa4_phys18']:.4f}`**.",
        f"- **Física + 40 Suelos (GBT):** caída ROC en `Neota` **`−{sp['spatial_roc_drop_wa2_soil58']:.4f}`** · en `Cache la Poudre` **`−{sp['spatial_roc_drop_wa4_soil58']:.4f}`**.",
        "",
        "## 3. Garantías conformales (α = 0.05, objetivo 95%)",
        "",
        f"- **Marginal:** `y=0` `{cf['marginal']['coverage_y0']*100:.2f}%`, `y=1` `{cf['marginal']['coverage_y1']*100:.2f}%`, HITL `{cf['marginal']['abstain_hitl_pct']:.2f}%`.",
        f"- **Mondrian:** `y=0` `{cf['mondrian']['coverage_y0']*100:.2f}%`, `y=1` `{cf['mondrian']['coverage_y1']*100:.2f}%`, HITL `{cf['mondrian']['abstain_hitl_pct']:.2f}%`.",
        "",
        "## 4. Simulación ilustrativa `25:1` y equidad territorial",
        "",
        f"> *{ec['disclaimer']}*",
        "",
        f"- Equidad por Área Silvestre (`WA1..WA4`): `ΔFPR = {eq['raw_delta_fpr_pp']} pp` (`{eq['raw_verdict']}`) → Equal-FPR `{eq['mit_delta_fpr_pp']} pp` (`{eq['mit_verdict']}`).",
        "",
    ]
    out_path.write_text("\n".join(lines), encoding="utf-8")
