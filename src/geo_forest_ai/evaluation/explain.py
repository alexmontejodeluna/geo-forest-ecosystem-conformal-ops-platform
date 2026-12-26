"""Permutation importance (15k cells) and exact IRLS log-odds rare-ecosystem case."""

from __future__ import annotations

from typing import Any

import numpy as np

from geo_forest_ai.config import PHYSICS_FEATURES, SEED, SPECIES_NAMES, WILDERNESS_NAMES
from geo_forest_ai.evaluation.benchmark import roc_auc_score
from geo_forest_ai.models.calibration import PlattCalibrator
from geo_forest_ai.models.gbt import FastBinnedGBTClassifier
from geo_forest_ai.models.logistic import IRLSLogisticRegression
from geo_forest_ai.models.preprocessing import SignedLogRobustScaler


def explain_model_and_case(
    X_te: np.ndarray,
    y_te: np.ndarray,
    cover_te: np.ndarray,
    wa_te: np.ndarray,
    scaler: SignedLogRobustScaler,
    irls: IRLSLogisticRegression,
    platt_irls: PlattCalibrator,
    gbt: FastBinnedGBTClassifier,
    platt_gbt: PlattCalibrator,
) -> dict[str, Any]:
    rng = np.random.default_rng(SEED + 77)
    sample_n = min(15_000, len(y_te))
    idx_s = rng.choice(len(y_te), size=sample_n, replace=False)
    Xs = X_te[idx_s]
    ys = y_te[idx_s]

    p_base = platt_gbt.predict_proba(gbt.predict_proba(Xs))
    base_roc = roc_auc_score(ys, p_base)

    perm_rows = []
    for j, name in enumerate(PHYSICS_FEATURES):
        drops = []
        for _ in range(5):
            Xp = Xs.copy()
            Xp[:, j] = rng.permutation(Xp[:, j])
            drops.append(base_roc - roc_auc_score(ys, platt_gbt.predict_proba(gbt.predict_proba(Xp))))
        perm_rows.append({"feature": name, "roc_auc_drop": round(float(np.mean(drops)), 5)})
    perm_rows.sort(key=lambda r: r["roc_auc_drop"], reverse=True)

    # Pick a real Cottonwood/Willow (4) or Krummholz (7) cell from test
    cands = np.where((cover_te == 4) | (cover_te == 7))[0]
    pick = int(cands[0]) if len(cands) > 0 else int(np.where(y_te == 1)[0][0])
    z_row = scaler.transform(X_te[pick : pick + 1])[0]
    contribs = irls.explain_row(z_row)
    wf = [
        {"feature": PHYSICS_FEATURES[j], "raw_value": round(float(X_te[pick, j]), 2), "log_odds": round(float(contribs[j]), 4)}
        for j in range(len(PHYSICS_FEATURES))
    ]
    wf.sort(key=lambda r: abs(r["log_odds"]), reverse=True)

    p_gbt_c = float(platt_gbt.predict_proba(gbt.predict_proba(X_te[pick : pick + 1]))[0])
    p_irls_c = float(platt_irls.predict_proba(irls.predict_proba(z_row.reshape(1, -1)))[0])

    return {
        "sample_size": int(sample_n),
        "baseline_roc_auc": round(float(base_roc), 4),
        "gbt_used_features_count": len(gbt.used_features_),
        "permutation_ranking": perm_rows,
        "permutation_top12": perm_rows[:12],
        "real_rare_cell_case": {
            "test_row_index": pick,
            "cover_type": int(cover_te[pick]),
            "species_name": SPECIES_NAMES[int(cover_te[pick])],
            "wilderness_name": WILDERNESS_NAMES[int(wa_te[pick])],
            "actual_rare_ecosystem": int(y_te[pick]),
            "gbt_platt_prob": round(p_gbt_c, 4),
            "irls_prob": round(p_irls_c, 4),
            "irls_intercept": round(float(irls.intercept_), 4),
            "waterfall_top10": wf[:10],
            "features": {PHYSICS_FEATURES[j]: round(float(X_te[pick, j]), 4) for j in range(len(PHYSICS_FEATURES))},
        },
    }
