"""Warehouse and SQL assertion tests for UCI #31 Covertype."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _metrics() -> dict:
    return json.loads((ROOT / "results" / "metrics.json").read_text(encoding="utf-8"))


def test_zero_synthetic_and_cell_count() -> None:
    m = _metrics()
    assert m["synthetic_rows"] == 0
    assert m["dataset"]["bronze_total_cells"] == 581_012
    assert m["dataset"]["rare_ecosystem_cells"] == 85_871


def test_all_eight_sql_assertions_pass() -> None:
    assertions = _metrics()["sql_assertions"]
    assert len(assertions) == 8
    assert all(a["passed"] for a in assertions)


def test_species_and_wilderness_summaries() -> None:
    ds = _metrics()["dataset"]
    assert len(ds["species_summary"]) == 7
    assert len(ds["wilderness_summary"]) == 4
    assert sum(s["cells"] for s in ds["species_summary"]) == 581_012


def test_physics_flags_detected() -> None:
    ds = _metrics()["dataset"]
    assert ds["neg_vd_hydro_cells"] > 50_000
    assert ds["hs3_zero_shadow_cells"] > 1_000
