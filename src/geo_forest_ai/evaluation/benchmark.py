"""7-model benchmark, 4-fold CV, Leave-Wilderness-Out shift & species conformal."""

from __future__ import annotations

from typing import Any

import numpy as np

from geo_forest_ai.config import CONFORMAL_ALPHA, SEED, SPECIES_NAMES
from geo_forest_ai.models.calibration import (
    IsotonicPAVACalibrator,
    PlattCalibrator,
    expected_calibration_error,
    reliability_bins,
)
from geo_forest_ai.models.conformal import SplitConformalClassifier
from geo_forest_ai.models.gbt import FastBinnedGBTClassifier
from geo_forest_ai.models.logistic import IRLSLogisticRegression
from geo_forest_ai.models.preprocessing import SignedLogRobustScaler


def roc_auc_score(y: np.ndarray, p: np.ndarray) -> float:
    pos = y == 1
    neg = y == 0
    n1 = int(np.sum(pos))
    n0 = int(np.sum(neg))
    if n1 == 0 or n0 == 0:
        return 0.5
    order = np.argsort(p, kind="mergesort")
    sp = p[order]
    n = len(sp)
    # Vectorized tie-safe average ranks
    ranks = np.empty(n, dtype=np.float64)
    _, start_idx, counts = np.unique(sp, return_index=True, return_counts=True)
    avg_ranks = start_idx + 0.5 * (counts + 1)
    r_sorted = np.repeat(avg_ranks, counts)
    ranks[order] = r_sorted
    u = float(np.sum(ranks[pos])) - n1 * (n1 + 1) * 0.5
    return float(u / (n1 * n0))


def pr_auc_score(y: np.ndarray, p: np.ndarray) -> float:
    n_pos = int(np.sum(y == 1))
    if n_pos == 0:
        return 0.0
    order = np.argsort(-p, kind="mergesort")
    ys = y[order]
    tps = np.cumsum(ys == 1)
    fps = np.cumsum(ys == 0)
    prec = tps / np.maximum(1, tps + fps)
    rec = tps / n_pos
    prev_rec = np.concatenate([[0.0], rec[:-1]])
    return float(np.sum((rec - prev_rec) * prec))


def binary_metrics(y: np.ndarray, p: np.ndarray, thr: float = 0.50) -> dict[str, Any]:
    pc = np.clip(p, 0.0, 1.0)
    pred = (pc >= thr).astype(np.int64)
    tp = int(np.sum((pred == 1) & (y == 1)))
    fp = int(np.sum((pred == 1) & (y == 0)))
    fn = int(np.sum((pred == 0) & (y == 1)))
    tn = int(np.sum((pred == 0) & (y == 0)))
    tpr = tp / max(1, tp + fn)
    fpr = fp / max(1, fp + tn)
    prec = tp / max(1, tp + fp)
    f1 = 2.0 * prec * tpr / max(1e-12, prec + tpr)
    return {
        "roc_auc": round(roc_auc_score(y, pc), 4),
        "pr_auc": round(pr_auc_score(y, pc), 4),
        "brier": round(float(np.mean((pc - y) ** 2)), 4),
        "ece": round(expected_calibration_error(y, pc), 4),
        "tpr": round(float(tpr), 4),
        "fpr": round(float(fpr), 4),
        "precision": round(float(prec), 4),
        "f1": round(float(f1), 4),
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "tn": tn,
    }


def _eval_lwo_target(
    y_cal: np.ndarray,
    p_cal_raw: np.ndarray,
    y_ev: np.ndarray,
    p_ev_raw: np.ndarray,
    platt_src: PlattCalibrator,
) -> dict[str, Any]:
    p_ev_src = platt_src.predict_proba(p_ev_raw)
    pl_local = PlattCalibrator().fit(p_cal_raw, y_cal)
    p_ev_loc = pl_local.predict_proba(p_ev_raw)
    m_raw = binary_metrics(y_ev, p_ev_src)
    m_loc = binary_metrics(y_ev, p_ev_loc)
    red = (m_raw["ece"] - m_loc["ece"]) / max(1e-6, m_raw["ece"]) * 100.0
    return {
        "eval_rows": int(len(y_ev)),
        "eval_rare_pct": round(float(y_ev.mean() * 100.0), 2),
        "raw": m_raw,
        "platt_local": m_loc,
        "ece_reduction_pct": round(float(red), 1),
    }


def run_benchmark(arrays: dict[str, np.ndarray]) -> dict[str, Any]:
    Xp = arrays["X_phys"]
    Xs = arrays["X_soil58"]
    y = arrays["y"]
    cover = arrays["cover"]

    tr, ca, te = arrays["tr_idx"], arrays["ca_idx"], arrays["te_idx"]
    Xp_tr, y_tr = Xp[tr], y[tr]
    Xp_ca, y_ca = Xp[ca], y[ca]
    Xp_te, y_te = Xp[te], y[te]

    # 1. Elevation-only baseline
    sc_e = SignedLogRobustScaler().fit(Xp_tr[:, [0]])
    m_e = IRLSLogisticRegression(l2=10.0).fit(sc_e.transform(Xp_tr[:, [0]]), y_tr)
    p_elev_te = m_e.predict_proba(sc_e.transform(Xp_te[:, [0]]))

    # 2. 10 raw continuous GIS features (IRLS)
    sc_10 = SignedLogRobustScaler().fit(Xp_tr[:, :10])
    m_10 = IRLSLogisticRegression(l2=15.0).fit(sc_10.transform(Xp_tr[:, :10]), y_tr)
    pl_10 = PlattCalibrator().fit(m_10.predict_proba(sc_10.transform(Xp_ca[:, :10])), y_ca)
    p_10_te = pl_10.predict_proba(m_10.predict_proba(sc_10.transform(Xp_te[:, :10])))

    # 3. 18 GIS physics features (IRLS + Platt)
    sc_18 = SignedLogRobustScaler().fit(Xp_tr)
    Z_tr, Z_ca, Z_te = sc_18.transform(Xp_tr), sc_18.transform(Xp_ca), sc_18.transform(Xp_te)
    irls18 = IRLSLogisticRegression(l2=15.0).fit(Z_tr, y_tr)
    pl_irls = PlattCalibrator().fit(irls18.predict_proba(Z_ca), y_ca)
    p_irls_ca = pl_irls.predict_proba(irls18.predict_proba(Z_ca))
    p_irls_te = pl_irls.predict_proba(irls18.predict_proba(Z_te))

    # 4. 18 GIS physics features (FastBinnedGBT: raw, Platt, PAVA)
    gbt18 = FastBinnedGBTClassifier(n_estimators=45, max_depth=3, learning_rate=0.09, min_leaf=50, n_bins=32).fit(Xp_tr, y_tr)
    p_g18_ca_raw = gbt18.predict_proba(Xp_ca)
    p_g18_te_raw = gbt18.predict_proba(Xp_te)
    pl_g18 = PlattCalibrator().fit(p_g18_ca_raw, y_ca)
    pv_g18 = IsotonicPAVACalibrator().fit(p_g18_ca_raw, y_ca)
    p_g18_ca = pl_g18.predict_proba(p_g18_ca_raw)
    p_g18_te = pl_g18.predict_proba(p_g18_te_raw)
    p_g18_pava_te = pv_g18.predict_proba(p_g18_te_raw)

    # 5. Full 58 features (18 physics + 40 Soil_Type one-hots) — random split winner
    gbt58 = FastBinnedGBTClassifier(n_estimators=40, max_depth=3, learning_rate=0.10, min_leaf=50, n_bins=32).fit(Xs[tr], y_tr)
    pl_g58 = PlattCalibrator().fit(gbt58.predict_proba(Xs[ca]), y_ca)
    p_g58_te = pl_g58.predict_proba(gbt58.predict_proba(Xs[te]))

    models_out = {
        "elevation_only_baseline": binary_metrics(y_te, p_elev_te),
        "topo_10raw_irls": binary_metrics(y_te, p_10_te),
        "topo_physics_18feat_irls": binary_metrics(y_te, p_irls_te),
        "topo_physics_18feat_gbt_raw": binary_metrics(y_te, p_g18_te_raw),
        "topo_physics_18feat_gbt_platt": binary_metrics(y_te, p_g18_te),
        "topo_physics_18feat_gbt_pava": binary_metrics(y_te, p_g18_pava_te),
        "full_soil58_gbt_platt": binary_metrics(y_te, p_g58_te),
    }

    # 6. Marginal vs Mondrian Conformal (alpha=0.05, target 95%) + per-species coverage
    cf_marg = SplitConformalClassifier(alpha=CONFORMAL_ALPHA, mondrian=False).fit(p_g18_ca, y_ca)
    cf_mond = SplitConformalClassifier(alpha=CONFORMAL_ALPHA, mondrian=True).fit(p_g18_ca, y_ca)
    in0_m, in1_m = cf_mond.predict_sets(p_g18_te)
    cov_te = np.where(y_te == 1, in1_m, in0_m)
    hitl_te = in0_m & in1_m
    empty_te = (~in0_m) & (~in1_m)

    species_cf = []
    cover_te = cover[te]
    for sp in range(1, 8):
        ms = cover_te == sp
        species_cf.append(
            {
                "cover_type": sp,
                "name": SPECIES_NAMES[sp],
                "is_rare": sp in (3, 4, 5, 6, 7),
                "test_cells": int(np.sum(ms)),
                "mondrian_coverage_pct": round(float(np.mean(cov_te[ms]) * 100.0), 2),
                "hitl_pct": round(float(np.mean(hitl_te[ms]) * 100.0), 2),
                "empty_pct": round(float(np.mean(empty_te[ms]) * 100.0), 2),
            }
        )

    # 7. 4-Fold Stratified CV on deterministic 120k stratified subsample (fast reproducible check)
    rng = np.random.default_rng(SEED + 10)
    cv_idx_l = []
    for cls in (0, 1):
        ci = np.where(y == cls)[0].copy()
        rng.shuffle(ci)
        take = int(round(120_000 * (len(ci) / len(y))))
        cv_idx_l.append(ci[:take])
    cv_idx = np.concatenate(cv_idx_l)
    rng.shuffle(cv_idx)
    folds = np.arange(len(cv_idx)) % 4
    cv_rows = []
    for f in range(4):
        ftr = cv_idx[folds != f]
        fte = cv_idx[folds == f]
        sc_f = SignedLogRobustScaler().fit(Xp[ftr])
        mi = IRLSLogisticRegression(l2=15.0).fit(sc_f.transform(Xp[ftr]), y[ftr])
        pi = mi.predict_proba(sc_f.transform(Xp[fte]))
        mg = FastBinnedGBTClassifier(n_estimators=40, max_depth=3, learning_rate=0.09, min_leaf=50, n_bins=32).fit(Xp[ftr], y[ftr])
        pg = mg.predict_proba(Xp[fte])
        cv_rows.append(
            {
                "fold": f + 1,
                "irls_roc": round(roc_auc_score(y[fte], pi), 4),
                "irls_pr": round(pr_auc_score(y[fte], pi), 4),
                "gbt_roc": round(roc_auc_score(y[fte], pg), 4),
                "gbt_pr": round(pr_auc_score(y[fte], pg), 4),
            }
        )

    # 8. Strict Spatial Block Transfer: Leave-Wilderness-Out (WA1+WA3 -> Unseen WA2 Neota & WA4 Cache la Poudre)
    s_tr, s_ca = arrays["src_tr_idx"], arrays["src_ca_idx"]
    w2_ca, w2_ev = arrays["wa2_cal_idx"], arrays["wa2_ev_idx"]
    w4_ca, w4_ev = arrays["wa4_cal_idx"], arrays["wa4_ev_idx"]

    gbt18_lwo = FastBinnedGBTClassifier(n_estimators=45, max_depth=3, learning_rate=0.09, min_leaf=50, n_bins=32).fit(Xp[s_tr], y[s_tr])
    pl18_lwo = PlattCalibrator().fit(gbt18_lwo.predict_proba(Xp[s_ca]), y[s_ca])
    src_in18 = binary_metrics(y[s_ca], pl18_lwo.predict_proba(gbt18_lwo.predict_proba(Xp[s_ca])))
    wa2_18 = _eval_lwo_target(y[w2_ca], gbt18_lwo.predict_proba(Xp[w2_ca]), y[w2_ev], gbt18_lwo.predict_proba(Xp[w2_ev]), pl18_lwo)
    wa4_18 = _eval_lwo_target(y[w4_ca], gbt18_lwo.predict_proba(Xp[w4_ca]), y[w4_ev], gbt18_lwo.predict_proba(Xp[w4_ev]), pl18_lwo)

    gbt58_lwo = FastBinnedGBTClassifier(n_estimators=40, max_depth=3, learning_rate=0.10, min_leaf=50, n_bins=32).fit(Xs[s_tr], y[s_tr])
    pl58_lwo = PlattCalibrator().fit(gbt58_lwo.predict_proba(Xs[s_ca]), y[s_ca])
    src_in58 = binary_metrics(y[s_ca], pl58_lwo.predict_proba(gbt58_lwo.predict_proba(Xs[s_ca])))
    wa2_58 = _eval_lwo_target(y[w2_ca], gbt58_lwo.predict_proba(Xs[w2_ca]), y[w2_ev], gbt58_lwo.predict_proba(Xs[w2_ev]), pl58_lwo)
    wa4_58 = _eval_lwo_target(y[w4_ca], gbt58_lwo.predict_proba(Xs[w4_ca]), y[w4_ev], gbt58_lwo.predict_proba(Xs[w4_ev]), pl58_lwo)

    spatial_shift = {
        "source_wildernesses": ["Rawah (WA1)", "Comanche Peak (WA3)"],
        "source_cal_rows": int(len(s_ca)),
        "physics_18_gbt": {
            "source_in_domain": src_in18,
            "unseen_wa2_neota": wa2_18,
            "unseen_wa4_cache_la_poudre": wa4_18,
        },
        "full_soil58_gbt": {
            "source_in_domain": src_in58,
            "unseen_wa2_neota": wa2_58,
            "unseen_wa4_cache_la_poudre": wa4_58,
        },
        "spatial_roc_drop_wa2_phys18": round(src_in18["roc_auc"] - wa2_18["raw"]["roc_auc"], 4),
        "spatial_roc_drop_wa4_phys18": round(src_in18["roc_auc"] - wa4_18["raw"]["roc_auc"], 4),
        "spatial_roc_drop_wa2_soil58": round(src_in58["roc_auc"] - wa2_58["raw"]["roc_auc"], 4),
        "spatial_roc_drop_wa4_soil58": round(src_in58["roc_auc"] - wa4_58["raw"]["roc_auc"], 4),
    }

    return {
        "metrics": {
            "models": models_out,
            "cv_4fold": {
                "subsample_note": "CV estratificada 4-fold sobre submuestra determinista de 120,000 celdas (seed=2036).",
                "folds": cv_rows,
                "irls_roc_mean": round(float(np.mean([r["irls_roc"] for r in cv_rows])), 4),
                "irls_roc_std": round(float(np.std([r["irls_roc"] for r in cv_rows])), 4),
                "irls_pr_mean": round(float(np.mean([r["irls_pr"] for r in cv_rows])), 4),
                "gbt_roc_mean": round(float(np.mean([r["gbt_roc"] for r in cv_rows])), 4),
                "gbt_roc_std": round(float(np.std([r["gbt_roc"] for r in cv_rows])), 4),
                "gbt_pr_mean": round(float(np.mean([r["gbt_pr"] for r in cv_rows])), 4),
            },
            "calibration_curves": {
                "raw": reliability_bins(y_te, p_g18_te_raw),
                "platt": reliability_bins(y_te, p_g18_te),
                "pava": reliability_bins(y_te, p_g18_pava_te),
            },
            "conformal": {
                "marginal": cf_marg.evaluate(p_g18_te, y_te),
                "mondrian": cf_mond.evaluate(p_g18_te, y_te),
                "by_species": species_cf,
            },
            "spatial_shift_lwo": spatial_shift,
        },
        "artifacts": {
            "scaler": sc_18,
            "irls": irls18,
            "platt_irls": pl_irls,
            "gbt": gbt18,
            "platt_gbt": pl_g18,
            "conformal_mondrian": cf_mond,
            "p_g18_ca": p_g18_ca,
            "p_g18_te": p_g18_te,
            "p_irls_te": p_irls_te,
            "p_elev_te": p_elev_te,
            "mond_in0_te": in0_m,
            "mond_in1_te": in1_m,
        },
    }
