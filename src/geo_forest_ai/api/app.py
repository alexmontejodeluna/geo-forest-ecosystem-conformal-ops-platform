"""FastAPI service exposing 15 endpoints for Covertype GIS, conformal & governance."""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

import numpy as np
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from geo_forest_ai.config import (
    BAYES_THRESHOLD,
    LEDGER_FILENAME,
    METRICS_FILENAME,
    RESULTS_DIR,
    SERVING_MODEL_FILENAME,
)
from geo_forest_ai.governance.ledger import AuditLedger

app = FastAPI(title="Geo Forest Ecosystem Conformal Ops API", version="1.0.0")
_BASE = Path(__file__).resolve().parents[3]


def _load(name: str) -> dict[str, Any]:
    p = _BASE / RESULTS_DIR / name
    if not p.exists():
        raise HTTPException(status_code=503, detail=f"Missing artifact: {name}. Run 'geo-ai run' first.")
    return json.loads(p.read_text(encoding="utf-8"))


class ScoreCellRequest(BaseModel):
    cell_ref: str = Field("DEMO-CELL")
    features: dict[str, float]


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "version": "1.0.0", "author": "Alejandro Montejo de Luna"}


@app.get("/dataset/summary")
def dataset_summary() -> dict[str, Any]:
    return _load(METRICS_FILENAME)["dataset"]


@app.get("/dataset/assertions")
def dataset_assertions() -> list[dict[str, Any]]:
    return _load(METRICS_FILENAME)["sql_assertions"]


@app.get("/gis/species")
def gis_species() -> list[dict[str, Any]]:
    return _load(METRICS_FILENAME)["dataset"]["species_summary"]


@app.get("/models/benchmark")
def models_benchmark() -> dict[str, Any]:
    return _load(METRICS_FILENAME)["benchmark"]["models"]


@app.get("/models/cv")
def models_cv() -> dict[str, Any]:
    return _load(METRICS_FILENAME)["benchmark"]["cv_4fold"]


@app.get("/models/spatial-shift")
def models_spatial_shift() -> dict[str, Any]:
    return _load(METRICS_FILENAME)["benchmark"]["spatial_shift_lwo"]


@app.get("/conformal/summary")
def conformal_summary() -> dict[str, Any]:
    cf = _load(METRICS_FILENAME)["benchmark"]["conformal"]
    return {"marginal": cf["marginal"], "mondrian": cf["mondrian"]}


@app.get("/conformal/species")
def conformal_species() -> list[dict[str, Any]]:
    return _load(METRICS_FILENAME)["benchmark"]["conformal"]["by_species"]


@app.get("/economics/policies")
def economics_policies() -> dict[str, Any]:
    return _load(METRICS_FILENAME)["economics"]


@app.get("/equity/wilderness")
def equity_wilderness() -> dict[str, Any]:
    return _load(METRICS_FILENAME)["equity"]


@app.get("/explain/global")
def explain_global() -> dict[str, Any]:
    ex = _load(METRICS_FILENAME)["explainability"]
    return {"permutation_top12": ex["permutation_top12"], "baseline_roc_auc": ex["baseline_roc_auc"]}


@app.get("/explain/case")
def explain_case() -> dict[str, Any]:
    return _load(METRICS_FILENAME)["explainability"]["real_rare_cell_case"]


@app.get("/ledger/verify")
def ledger_verify() -> dict[str, Any]:
    p = _BASE / RESULTS_DIR / LEDGER_FILENAME
    if not p.exists():
        raise HTTPException(status_code=503, detail="Audit ledger missing.")
    return AuditLedger(p).verify()


@app.post("/predict/ecosystem")
def predict_ecosystem(req: ScoreCellRequest) -> dict[str, Any]:
    if not req.features:
        raise HTTPException(status_code=422, detail="features dict cannot be empty")
    art = _load(SERVING_MODEL_FILENAME)
    names = art["feature_names"]
    meds = art["train_medians"]
    x = np.asarray([float(req.features.get(n, meds[i])) for i, n in enumerate(names)], dtype=np.float64)
    slog = np.sign(x) * np.log1p(np.abs(x))
    z = np.clip(
        (slog - np.asarray(art["scaler"]["median"])) / np.asarray(art["scaler"]["scale"]),
        -float(art["scaler"]["clip"]),
        float(art["scaler"]["clip"]),
    )
    raw_logit = float(art["irls"]["intercept"] + z @ np.asarray(art["irls"]["coef"]))
    raw_p = 1.0 / (1.0 + math.exp(-max(-35.0, min(35.0, raw_logit))))
    pc = max(1e-6, min(1.0 - 1e-6, raw_p))
    pl_logit = float(art["platt_irls"]["a"]) * math.log(pc / (1.0 - pc)) + float(art["platt_irls"]["b"])
    p_rare = 1.0 / (1.0 + math.exp(-max(-35.0, min(35.0, pl_logit))))
    q0 = float(art["conformal_mondrian"]["q0"])
    q1 = float(art["conformal_mondrian"]["q1"])
    in0 = p_rare <= q0
    in1 = (1.0 - p_rare) <= q1
    return {
        "cell_ref": req.cell_ref,
        "rare_ecosystem_prob": round(p_rare, 4),
        "alert_survey": p_rare >= BAYES_THRESHOLD,
        "mondrian_prediction_set": [lbl for lbl, ok in ((0, in0), (1, in1)) if ok],
        "requires_drone_hitl": in0 and in1,
    }
