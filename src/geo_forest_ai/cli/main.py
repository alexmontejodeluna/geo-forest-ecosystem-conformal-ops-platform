"""CLI entrypoint (geo-ai) with 8 subcommands."""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import numpy as np

from geo_forest_ai.config import (
    LEDGER_FILENAME,
    METRICS_FILENAME,
    RESULTS_DIR,
    SERVING_MODEL_FILENAME,
)
from geo_forest_ai.governance.ledger import AuditLedger
from geo_forest_ai.pipeline import run_pipeline


def main() -> None:
    parser = argparse.ArgumentParser(prog="geo-ai", description="Geo Forest Ecosystem Conformal Ops CLI (UCI #31)")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("run")
    sub.add_parser("verify-saved")
    sub.add_parser("summary")
    sub.add_parser("gis-audit")
    sub.add_parser("shift")
    sub.add_parser("equity")
    sub.add_parser("economics")
    ps = sub.add_parser("score")
    ps.add_argument("json_path", type=Path)
    args = parser.parse_args()
    root = Path.cwd()

    if args.cmd == "run":
        m = run_pipeline(root)
        g = m["benchmark"]["models"]["topo_physics_18feat_gbt_platt"]
        print(
            json.dumps(
                {
                    "status": "ok",
                    "cells": m["dataset"]["bronze_total_cells"],
                    "gbt_roc": g["roc_auc"],
                    "gbt_pr": g["pr_auc"],
                    "ledger_rows": m["ledger"]["rows"],
                    "ledger_valid": m["ledger"]["valid"],
                    "elapsed_seconds": m["elapsed_seconds"],
                },
                indent=2,
            )
        )
        return

    m = json.loads((root / RESULTS_DIR / METRICS_FILENAME).read_text(encoding="utf-8"))
    if args.cmd == "verify-saved":
        led = AuditLedger(root / RESULTS_DIR / LEDGER_FILENAME).verify()
        assert m["synthetic_rows"] == 0 and m["dataset"]["bronze_total_cells"] == 581_012
        assert all(a["passed"] for a in m["sql_assertions"])
        assert led["valid"] and led["rows"] >= 60
        for ch in m["charts"]:
            assert (root / "assets" / ch).exists()
        assert (root / "docs" / "index.html").exists()
        print(json.dumps({"verified": True, "cells": 581_012, "ledger": led}, indent=2))
    elif args.cmd == "summary":
        print(json.dumps({"gbt_platt": m["benchmark"]["models"]["topo_physics_18feat_gbt_platt"], "mondrian": m["benchmark"]["conformal"]["mondrian"]}, indent=2))
    elif args.cmd == "gis-audit":
        print(json.dumps(m["dataset"]["wilderness_summary"], indent=2))
    elif args.cmd == "shift":
        print(json.dumps(m["benchmark"]["spatial_shift_lwo"], indent=2))
    elif args.cmd == "equity":
        print(json.dumps(m["equity"], indent=2))
    elif args.cmd == "economics":
        print(json.dumps(m["economics"], indent=2))
    elif args.cmd == "score":
        art = json.loads((root / RESULTS_DIR / SERVING_MODEL_FILENAME).read_text(encoding="utf-8"))
        feats = json.loads(args.json_path.read_text(encoding="utf-8"))["features"]
        x = np.asarray([float(feats.get(n, art["train_medians"][i])) for i, n in enumerate(art["feature_names"])], dtype=np.float64)
        slog = np.sign(x) * np.log1p(np.abs(x))
        z = np.clip((slog - np.asarray(art["scaler"]["median"])) / np.asarray(art["scaler"]["scale"]), -float(art["scaler"]["clip"]), float(art["scaler"]["clip"]))
        raw_logit = float(art["irls"]["intercept"] + z @ np.asarray(art["irls"]["coef"]))
        raw_p = 1.0 / (1.0 + math.exp(-max(-35.0, min(35.0, raw_logit))))
        pc = max(1e-6, min(1.0 - 1e-6, raw_p))
        pl_logit = float(art["platt_irls"]["a"]) * math.log(pc / (1.0 - pc)) + float(art["platt_irls"]["b"])
        p_rare = 1.0 / (1.0 + math.exp(-max(-35.0, min(35.0, pl_logit))))
        print(json.dumps({"rare_ecosystem_prob": round(p_rare, 4), "raw_log_odds": round(raw_logit, 4)}, indent=2))


if __name__ == "__main__":
    main()
