"""Wilderness-area and elevation-band equity audit with Equal-FPR calibration."""

from __future__ import annotations

from typing import Any

import numpy as np

from geo_forest_ai.config import BAYES_THRESHOLD, ELEVATION_BANDS, WILDERNESS_NAMES
from geo_forest_ai.evaluation.benchmark import roc_auc_score


def _verdict(delta_pp: float) -> str:
    if delta_pp <= 5.0:
        return "PASS"
    if delta_pp <= 12.0:
        return "REVIEW_REQUIRED"
    return "FAIL"


def _rates(y: np.ndarray, pred: np.ndarray) -> tuple[float, float]:
    pos = y == 1
    neg = y == 0
    tpr = float(np.mean(pred[pos])) * 100.0 if np.any(pos) else 0.0
    fpr = float(np.mean(pred[neg])) * 100.0 if np.any(neg) else 0.0
    return tpr, fpr


def evaluate_equity(
    y_cal: np.ndarray,
    p_cal: np.ndarray,
    wa_cal: np.ndarray,
    y_te: np.ndarray,
    p_te: np.ndarray,
    wa_te: np.ndarray,
    eband_te: np.ndarray,
) -> dict[str, Any]:
    _, target_fpr_pct = _rates(y_cal, (p_cal >= BAYES_THRESHOLD).astype(np.int64))
    target_fpr = target_fpr_pct / 100.0

    by_wa = []
    rfprs, rtprs, mfprs, mtprs = [], [], [], []
    for wid in (1, 2, 3, 4):
        mc = wa_cal == wid
        mt = wa_te == wid
        neg_sc = p_cal[mc & (y_cal == 0)]
        thr_eq = float(np.quantile(neg_sc, max(0.0, min(1.0, 1.0 - target_fpr)))) if len(neg_sc) >= 10 else BAYES_THRESHOLD
        rt, rf = _rates(y_te[mt], (p_te[mt] >= BAYES_THRESHOLD).astype(np.int64))
        mtpr, mfpr = _rates(y_te[mt], (p_te[mt] >= thr_eq).astype(np.int64))
        rfprs.append(rf)
        rtprs.append(rt)
        mfprs.append(mfpr)
        mtprs.append(mtpr)
        by_wa.append(
            {
                "wilderness_id": wid,
                "name": WILDERNESS_NAMES[wid],
                "test_cells": int(np.sum(mt)),
                "rare_pct": round(float(y_te[mt].mean() * 100.0), 2),
                "roc_auc": round(roc_auc_score(y_te[mt], p_te[mt]), 4),
                "raw_fpr_pct": round(rf, 2),
                "raw_tpr_pct": round(rt, 2),
                "mit_fpr_pct": round(mfpr, 2),
                "mit_tpr_pct": round(mtpr, 2),
                "equal_fpr_threshold": round(thr_eq, 4),
            }
        )

    raw_dfpr = max(rfprs) - min(rfprs)
    raw_dtpr = max(rtprs) - min(rtprs)
    mit_dfpr = max(mfprs) - min(mfprs)
    mit_dtpr = max(mtprs) - min(mtprs)

    by_elev = []
    for bi, (lbl, _, _) in enumerate(ELEVATION_BANDS):
        me = eband_te == bi
        if not np.any(me):
            continue
        et, ef = _rates(y_te[me], (p_te[me] >= BAYES_THRESHOLD).astype(np.int64))
        by_elev.append(
            {
                "band": lbl,
                "test_cells": int(np.sum(me)),
                "rare_pct": round(float(y_te[me].mean() * 100.0), 2),
                "roc_auc": round(roc_auc_score(y_te[me], p_te[me]), 4),
                "fpr_pct": round(ef, 2),
                "tpr_pct": round(et, 2),
            }
        )

    return {
        "bayes_threshold": round(BAYES_THRESHOLD, 4),
        "target_cal_fpr_pct": round(target_fpr_pct, 2),
        "raw_delta_fpr_pp": round(raw_dfpr, 2),
        "raw_delta_tpr_pp": round(raw_dtpr, 2),
        "raw_verdict": _verdict(raw_dfpr),
        "mit_delta_fpr_pp": round(mit_dfpr, 2),
        "mit_delta_tpr_pp": round(mit_dtpr, 2),
        "mit_verdict": _verdict(mit_dfpr),
        "by_wilderness": by_wa,
        "by_elevation_band": by_elev,
    }
