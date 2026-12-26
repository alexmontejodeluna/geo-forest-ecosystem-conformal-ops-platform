"""FastAPI 15-endpoint contract tests."""

from __future__ import annotations

import json
from pathlib import Path

from fastapi.testclient import TestClient

from geo_forest_ai.api.app import app

ROOT = Path(__file__).resolve().parents[1]
client = TestClient(app)


def test_read_endpoints_ok() -> None:
    paths = [
        "/health",
        "/dataset/summary",
        "/dataset/assertions",
        "/gis/species",
        "/models/benchmark",
        "/models/cv",
        "/models/spatial-shift",
        "/conformal/summary",
        "/conformal/species",
        "/economics/policies",
        "/equity/wilderness",
        "/explain/global",
        "/explain/case",
        "/ledger/verify",
    ]
    for p in paths:
        r = client.get(p)
        assert r.status_code == 200, f"{p} returned {r.status_code}"
    assert client.get("/ledger/verify").json()["valid"] is True


def test_predict_real_rare_cell() -> None:
    sample = json.loads((ROOT / "examples" / "sample_rare_ecosystem_cell.json").read_text(encoding="utf-8"))
    r = client.post("/predict/ecosystem", json=sample)
    assert r.status_code == 200
    assert 0.0 <= r.json()["rare_ecosystem_prob"] <= 1.0


def test_predict_rejects_empty_features() -> None:
    r = client.post("/predict/ecosystem", json={"cell_ref": "X", "features": {}})
    assert r.status_code == 422
