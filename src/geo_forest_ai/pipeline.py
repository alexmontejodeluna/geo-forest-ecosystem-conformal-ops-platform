"""End-to-end orchestration pipeline for UCI #31 Covertype GIS platform."""

from __future__ import annotations

import csv
import json
import time
from pathlib import Path
from typing import Any

import numpy as np

from geo_forest_ai.config import (
    ASSETS_DIR,
    AUTHOR,
    DATASET_DOI,
    DATASET_NAME,
    DOCS_DIR,
    DOSSIER_FILENAME,
    EXAMPLES_DIR,
    LEDGER_FILENAME,
    METRICS_FILENAME,
    PHYSICS_FEATURES,
    PLATFORM_NAME,
    RESULTS_DIR,
    SERVING_MODEL_FILENAME,
    VERSION,
)
from geo_forest_ai.data.ingest import build_warehouse
from geo_forest_ai.evaluation.benchmark import run_benchmark
from geo_forest_ai.evaluation.economics import evaluate_economics
from geo_forest_ai.evaluation.equity import evaluate_equity
from geo_forest_ai.evaluation.explain import explain_model_and_case
from geo_forest_ai.governance.dossier import write_dossier
from geo_forest_ai.governance.ledger import AuditLedger
from geo_forest_ai.reporting.charts import generate_all_charts
from geo_forest_ai.web.studio_builder import build_studio_html


def _write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    if not rows:
        return
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def run_pipeline(root: Path) -> dict[str, Any]:
    t0 = time.perf_counter()
    results_dir = root / RESULTS_DIR
    results_dir.mkdir(parents=True, exist_ok=True)
    examples_dir = root / EXAMPLES_DIR
    examples_dir.mkdir(parents=True, exist_ok=True)

    wh = build_warehouse(root)
    ar = wh["arrays"]
    bm_res = run_benchmark(ar)
    bm = bm_res["metrics"]
    arts = bm_res["artifacts"]

    te, ca, tr = ar["te_idx"], ar["ca_idx"], ar["tr_idx"]

    eco = evaluate_economics(
        y_te=ar["y"][te],
        p_elev=arts["p_elev_te"],
        p_irls=arts["p_irls_te"],
        p_gbt=arts["p_g18_te"],
        mond_in0=arts["mond_in0_te"],
        mond_in1=arts["mond_in1_te"],
    )

    eq = evaluate_equity(
        y_cal=ar["y"][ca],
        p_cal=arts["p_g18_ca"],
        wa_cal=ar["wa_id"][ca],
        y_te=ar["y"][te],
        p_te=arts["p_g18_te"],
        wa_te=ar["wa_id"][te],
        eband_te=ar["elev_band"][te],
    )

    ex = explain_model_and_case(
        X_te=ar["X_phys"][te],
        y_te=ar["y"][te],
        cover_te=ar["cover"][te],
        wa_te=ar["wa_id"][te],
        scaler=arts["scaler"],
        irls=arts["irls"],
        platt_irls=arts["platt_irls"],
        gbt=arts["gbt"],
        platt_gbt=arts["platt_gbt"],
    )

    # SHA-256 append-only governance ledger (>= 60 events)
    ledger = AuditLedger(results_dir / LEDGER_FILENAME)
    ledger.reset()
    ledger.append("PIPELINE_START", {"platform": PLATFORM_NAME, "version": VERSION, "dataset": DATASET_NAME})
    ledger.append("DATASET_VERIFIED", {"sha256": wh["summary"]["zip_sha256"], "cells": wh["summary"]["bronze_total_cells"]})
    for a in wh["sql_assertions"]:
        ledger.append("SQL_ASSERTION", a)
    for ws in wh["summary"]["wilderness_summary"]:
        ledger.append("WILDERNESS_AUDIT", ws)
    for sp in wh["summary"]["species_summary"]:
        ledger.append("SPECIES_AUDIT", sp)
    for mn, mv in bm["models"].items():
        ledger.append("MODEL_EVAL", {"model": mn, "roc_auc": mv["roc_auc"], "pr_auc": mv["pr_auc"], "ece": mv["ece"]})
    for fr in bm["cv_4fold"]["folds"]:
        ledger.append("CV_FOLD", fr)
    ledger.append("CONFORMAL_MARGINAL", bm["conformal"]["marginal"])
    ledger.append("CONFORMAL_MONDRIAN", bm["conformal"]["mondrian"])
    for sc in bm["conformal"]["by_species"]:
        ledger.append("CONFORMAL_SPECIES", sc)
    ledger.append("SPATIAL_SHIFT_LWO", {"wa2_drop_p18": bm["spatial_shift_lwo"]["spatial_roc_drop_wa2_phys18"], "wa4_drop_p18": bm["spatial_shift_lwo"]["spatial_roc_drop_wa4_phys18"]})
    for pk, pv in eco["policies"].items():
        ledger.append("ECONOMICS_POLICY", {"policy": pk, "total_cost_eur": pv["total_cost_eur"]})
    for wr in eq["by_wilderness"]:
        ledger.append("EQUITY_WILDERNESS", wr)
    for pr in ex["permutation_ranking"]:
        ledger.append("PERMUTATION_IMPORTANCE", pr)
    ledger.append("CASE_EXPLANATION", {"species": ex["real_rare_cell_case"]["species_name"]})
    led_status = ledger.verify()

    elapsed = round(time.perf_counter() - t0, 2)
    metrics: dict[str, Any] = {
        "platform": PLATFORM_NAME,
        "version": VERSION,
        "author": AUTHOR,
        "dataset_name": DATASET_NAME,
        "dataset_doi": DATASET_DOI,
        "synthetic_rows": 0,
        "elapsed_seconds": elapsed,
        "dataset": wh["summary"],
        "sql_assertions": wh["sql_assertions"],
        "benchmark": bm,
        "economics": eco,
        "equity": eq,
        "explainability": ex,
        "ledger": led_status,
    }

    charts = generate_all_charts(metrics, root / ASSETS_DIR)
    metrics["charts"] = charts

    serving = {
        "feature_names": list(PHYSICS_FEATURES),
        "train_medians": np.median(ar["X_phys"][tr], axis=0).tolist(),
        "scaler": arts["scaler"].to_dict(),
        "irls": arts["irls"].to_dict(),
        "platt_irls": arts["platt_irls"].to_dict(),
        "conformal_mondrian": {
            "alpha": float(arts["conformal_mondrian"].alpha),
            "q0": float(arts["conformal_mondrian"].q0_),
            "q1": float(arts["conformal_mondrian"].q1_),
        },
    }
    (results_dir / SERVING_MODEL_FILENAME).write_text(json.dumps(serving, indent=2), encoding="utf-8")

    case = ex["real_rare_cell_case"]
    (examples_dir / "sample_rare_ecosystem_cell.json").write_text(
        json.dumps({"cell_ref": f"CELL-{case['test_row_index']}", "features": case["features"]}, indent=2),
        encoding="utf-8",
    )

    _write_csv(results_dir / "model_benchmark_summary.csv", [{"model": k, **v} for k, v in bm["models"].items()])
    _write_csv(results_dir / "wilderness_equity_summary.csv", eq["by_wilderness"])

    write_dossier(metrics, results_dir / DOSSIER_FILENAME)
    (results_dir / METRICS_FILENAME).write_text(json.dumps(metrics, indent=2, ensure_ascii=False), encoding="utf-8")
    build_studio_html(metrics, root / DOCS_DIR / "index.html")
    return metrics
