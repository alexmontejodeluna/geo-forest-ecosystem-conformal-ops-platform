"""Benchmark, 4-fold CV & Leave-Wilderness-Out spatial shift tests."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _metrics() -> dict:
    return json.loads((ROOT / "results" / "metrics.json").read_text(encoding="utf-8"))


def test_full_models_beat_elevation_baseline() -> None:
    m = _metrics()["benchmark"]["models"]
    base = m["elevation_only_baseline"]["roc_auc"]
    assert m["topo_physics_18feat_irls"]["roc_auc"] > base
    assert m["topo_physics_18feat_gbt_platt"]["roc_auc"] > base
    assert m["full_soil58_gbt_platt"]["roc_auc"] > m["topo_physics_18feat_gbt_platt"]["roc_auc"] - 0.05


def test_cv_4fold_populated() -> None:
    cv = _metrics()["benchmark"]["cv_4fold"]
    assert len(cv["folds"]) == 4
    assert cv["gbt_roc_mean"] > 0.70
    assert cv["irls_roc_mean"] > 0.65


def test_spatial_lwo_targets_populated() -> None:
    sp = _metrics()["benchmark"]["spatial_shift_lwo"]
    for key in ("physics_18_gbt", "full_soil58_gbt"):
        assert sp[key]["unseen_wa2_neota"]["eval_rows"] > 20_000
        assert sp[key]["unseen_wa4_cache_la_poudre"]["eval_rows"] > 30_000
