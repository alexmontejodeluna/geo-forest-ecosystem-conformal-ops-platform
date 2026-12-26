"""Illustrative EU Nature Restoration / Forestry monitoring cost simulator (25:1)."""

from __future__ import annotations

from typing import Any

import numpy as np

from geo_forest_ai.config import (
    BAYES_THRESHOLD,
    COST_FN_EUR,
    COST_FP_EUR,
    COST_HITL_DRONE_EUR,
    HITL_CATCH_RATE,
    HITL_FP_CONFIRM_RATE,
)


def _cost_row(y: np.ndarray, alert: np.ndarray, hitl: np.ndarray | None = None) -> dict[str, Any]:
    n_pos = int(np.sum(y == 1))
    if hitl is None:
        tp = int(np.sum((alert == 1) & (y == 1)))
        fp = int(np.sum((alert == 1) & (y == 0)))
        fn = n_pos - tp
        h_n = 0
        fn_eff, fp_eff = float(fn), float(fp)
    else:
        direct = alert & (~hitl)
        tp_d = int(np.sum(direct & (y == 1)))
        fp_d = int(np.sum(direct & (y == 0)))
        h_pos = int(np.sum(hitl & (y == 1)))
        h_neg = int(np.sum(hitl & (y == 0)))
        h_n = h_pos + h_neg
        tp_eff = tp_d + h_pos * HITL_CATCH_RATE
        fp_eff = fp_d + h_neg * HITL_FP_CONFIRM_RATE
        fn_eff = n_pos - tp_eff

    fn_cost = fn_eff * COST_FN_EUR
    fp_cost = fp_eff * COST_FP_EUR
    h_cost = h_n * COST_HITL_DRONE_EUR
    total = fn_cost + fp_cost + h_cost
    base = n_pos * COST_FN_EUR
    return {
        "total_cost_eur": round(total, 2),
        "fn_cost_eur": round(fn_cost, 2),
        "fp_cost_eur": round(fp_cost, 2),
        "hitl_cost_eur": round(h_cost, 2),
        "catch_rate_pct": round((n_pos - fn_eff) / max(1, n_pos) * 100.0, 2),
        "missed_fn": round(fn_eff, 1),
        "false_fp": round(fp_eff, 1),
        "hitl_cells": int(h_n),
        "hitl_pct": round(h_n / max(1, len(y)) * 100.0, 2),
        "savings_vs_none_pct": round((base - total) / max(1.0, base) * 100.0, 2),
    }


def evaluate_economics(
    y_te: np.ndarray,
    p_elev: np.ndarray,
    p_irls: np.ndarray,
    p_gbt: np.ndarray,
    mond_in0: np.ndarray,
    mond_in1: np.ndarray,
) -> dict[str, Any]:
    policies = {
        "no_monitoring": _cost_row(y_te, np.zeros(len(y_te), dtype=bool)),
        "survey_all_cells": _cost_row(y_te, np.ones(len(y_te), dtype=bool)),
        "elevation_bayes": _cost_row(y_te, p_elev >= BAYES_THRESHOLD),
        "gbt_thr_050": _cost_row(y_te, p_gbt >= 0.50),
        "irls_bayes_optimal": _cost_row(y_te, p_irls >= BAYES_THRESHOLD),
        "gbt_bayes_optimal": _cost_row(y_te, p_gbt >= BAYES_THRESHOLD),
        "mondrian_hitl_drone": _cost_row(
            y_te,
            alert=mond_in1 & (~mond_in0),
            hitl=mond_in0 & mond_in1,
        ),
    }

    sweep = []
    for t in np.linspace(0.01, 0.50, 18):
        r = _cost_row(y_te, p_gbt >= float(t))
        sweep.append({"threshold": round(float(t), 4), "total_cost_eur": r["total_cost_eur"], "catch_rate_pct": r["catch_rate_pct"]})

    return {
        "disclaimer": (
            "Tarifas de monitorización forestal ilustrativas (no constituyen presupuesto público oficial): "
            "FP inspecc. campo/satélite €18, FN pérdida hábitat €450 (ratio 25:1, Bayes p*=0.0385), "
            "HITL dron €4 (80% captura / 20% confirmación FP)."
        ),
        "assumptions": {
            "cost_fp_eur": COST_FP_EUR,
            "cost_fn_eur": COST_FN_EUR,
            "cost_hitl_eur": COST_HITL_DRONE_EUR,
            "bayes_threshold": round(BAYES_THRESHOLD, 4),
            "test_cells": int(len(y_te)),
            "test_rare_cells": int(np.sum(y_te == 1)),
        },
        "policies": policies,
        "threshold_sweep": sweep,
    }
