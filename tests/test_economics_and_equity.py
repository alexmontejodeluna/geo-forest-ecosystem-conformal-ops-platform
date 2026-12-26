"""25:1 forestry cost, Mondrian conformal & wilderness equity tests."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _metrics() -> dict:
    return json.loads((ROOT / "results" / "metrics.json").read_text(encoding="utf-8"))


def test_bayes_optimal_beats_no_monitoring_and_thr_050() -> None:
    pol = _metrics()["economics"]["policies"]
    assert pol["gbt_bayes_optimal"]["total_cost_eur"] < pol["no_monitoring"]["total_cost_eur"]
    assert pol["gbt_bayes_optimal"]["total_cost_eur"] < pol["gbt_thr_050"]["total_cost_eur"]


def test_mondrian_protects_rare_ecosystems() -> None:
    cf = _metrics()["benchmark"]["conformal"]
    assert cf["mondrian"]["coverage_y1"] >= 0.90
    assert cf["mondrian"]["coverage_y0"] >= 0.90
    assert len(cf["by_species"]) == 7


def test_equity_wilderness_and_elevation_present() -> None:
    eq = _metrics()["equity"]
    assert len(eq["by_wilderness"]) == 4
    assert len(eq["by_elevation_band"]) == 4
    assert eq["mit_delta_fpr_pp"] <= eq["raw_delta_fpr_pp"] + 1e-6
