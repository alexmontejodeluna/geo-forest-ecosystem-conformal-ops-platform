"""Download UCI #31 Covertype zip and build Medallion GIS SQLite warehouse."""

from __future__ import annotations

import gzip
import hashlib
import io
import sqlite3
import urllib.request
import zipfile
from pathlib import Path
from typing import Any

import numpy as np

from geo_forest_ai.config import (
    DATASET_URL,
    ELEVATION_BANDS,
    PHYSICS_FEATURES,
    RAW_DIR,
    RAW_ZIP_FILENAME,
    RESULTS_DIR,
    SEED,
    SPECIES_NAMES,
    WAREHOUSE_FILENAME,
    WILDERNESS_NAMES,
)


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def ensure_dataset(root: Path) -> tuple[Path, str, int]:
    raw_dir = root / RAW_DIR
    raw_dir.mkdir(parents=True, exist_ok=True)
    zip_path = raw_dir / RAW_ZIP_FILENAME
    if not zip_path.exists() or zip_path.stat().st_size < 5_000_000:
        req = urllib.request.Request(DATASET_URL, headers={"User-Agent": "geo-forest-ai/1.0"})
        with urllib.request.urlopen(req, timeout=120) as resp, zip_path.open("wb") as out:
            while True:
                chunk = resp.read(1 << 20)
                if not chunk:
                    break
                out.write(chunk)
    return zip_path, _sha256_file(zip_path), zip_path.stat().st_size


def _load_covertype_array(zip_path: Path) -> tuple[np.ndarray, str]:
    with zipfile.ZipFile(zip_path, "r") as zf:
        candidates = [n for n in zf.namelist() if any(s in n.lower() for s in ("covtype.data", "data.csv", ".data"))]
        # Prefer covtype.data.gz or .data over readme/info
        candidates = [n for n in candidates if not n.lower().endswith((".info", ".txt", ".old"))]
        if not candidates:
            raise FileNotFoundError(f"No data member found inside {zip_path}: {zf.namelist()}")
        member = sorted(candidates, key=lambda s: (0 if s.endswith(".gz") else 1, len(s)))[0]
        raw_bytes = zf.read(member)

    if member.lower().endswith(".gz"):
        with gzip.GzipFile(fileobj=io.BytesIO(raw_bytes)) as gf:
            text_bytes = gf.read()
    else:
        text_bytes = raw_bytes

    first_nl = text_bytes.find(b"\n")
    first_line = text_bytes[:first_nl].decode("utf-8", errors="ignore").strip()
    skip = 1 if (first_line and not first_line[0].lstrip("-").isdigit()) else 0
    arr = np.loadtxt(io.BytesIO(text_bytes), delimiter=",", dtype=np.int32, skiprows=skip)
    if arr.ndim != 2 or arr.shape[1] != 55:
        raise ValueError(f"Unexpected Covertype shape: {arr.shape}")
    return arr, member


def _engineer_physics(raw10: np.ndarray) -> np.ndarray:
    x = raw10.astype(np.float64)
    elev = x[:, 0]
    aspect = x[:, 1]
    hd_hydro = x[:, 3]
    vd_hydro = x[:, 4]
    hd_road = x[:, 5]
    hs9 = x[:, 6]
    hs_noon = x[:, 7]
    hs3 = x[:, 8]
    hd_fire = x[:, 9]

    euclid = np.sqrt(hd_hydro * hd_hydro + vd_hydro * vd_hydro)
    rad = np.deg2rad(aspect)
    a_sin = np.sin(rad)
    a_cos = np.cos(rad)
    water_elev = elev - vd_hydro
    hs_mean = (hs9 + hs_noon + hs3) / 3.0
    hs_range = hs9 - hs3
    rf_ratio = np.log1p(np.maximum(0.0, hd_road)) - np.log1p(np.maximum(0.0, hd_fire))
    below_flag = (vd_hydro < 0.0).astype(np.float64)

    extra = np.column_stack([euclid, a_sin, a_cos, water_elev, hs_mean, hs_range, rf_ratio, below_flag])
    return np.hstack([x, extra])


def _elev_band_arr(elev: np.ndarray) -> np.ndarray:
    bands = np.empty(len(elev), dtype=np.int32)
    bands[elev < 2600] = 0
    bands[(elev >= 2600) & (elev < 2900)] = 1
    bands[(elev >= 2900) & (elev < 3150)] = 2
    bands[elev >= 3150] = 3
    return bands


def _stratified_split_indices(y: np.ndarray, fracs: tuple[float, float, float], seed: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    rng = np.random.default_rng(seed)
    tr_l, ca_l, te_l = [], [], []
    for cls in (0, 1):
        idx = np.where(y == cls)[0]
        rng.shuffle(idx)
        n1 = int(round(len(idx) * fracs[0]))
        n2 = n1 + int(round(len(idx) * fracs[1]))
        tr_l.append(idx[:n1])
        ca_l.append(idx[n1:n2])
        te_l.append(idx[n2:])
    tr = np.concatenate(tr_l)
    ca = np.concatenate(ca_l)
    te = np.concatenate(te_l)
    rng.shuffle(tr)
    rng.shuffle(ca)
    rng.shuffle(te)
    return tr, ca, te


def _stratified_take_k(y: np.ndarray, pool_idx: np.ndarray, k: int, seed: int) -> tuple[np.ndarray, np.ndarray]:
    rng = np.random.default_rng(seed)
    yp = y[pool_idx]
    sel = []
    rem = []
    for cls in (0, 1):
        c_idx = pool_idx[yp == cls].copy()
        rng.shuffle(c_idx)
        n_take = max(10, int(round(k * (len(c_idx) / len(pool_idx)))))
        n_take = min(n_take, len(c_idx) - 10)
        sel.append(c_idx[:n_take])
        rem.append(c_idx[n_take:])
    s_arr = np.concatenate(sel)
    r_arr = np.concatenate(rem)
    rng.shuffle(s_arr)
    rng.shuffle(r_arr)
    return s_arr, r_arr


def build_warehouse(root: Path) -> dict[str, Any]:
    zip_path, zip_sha256, zip_bytes = ensure_dataset(root)
    arr, member_name = _load_covertype_array(zip_path)
    n_rows = int(arr.shape[0])

    raw10 = arr[:, :10]
    wa_onehot = arr[:, 10:14]
    soil_onehot = arr[:, 14:54]
    cover = arr[:, 54]

    wa_sum = wa_onehot.sum(axis=1)
    soil_sum = soil_onehot.sum(axis=1)
    wa_mutex_viol = int(np.sum(wa_sum != 1))
    soil_mutex_viol = int(np.sum(soil_sum != 1))

    wa_id = np.argmax(wa_onehot, axis=1) + 1  # 1..4
    soil_id = np.argmax(soil_onehot, axis=1) + 1  # 1..40
    y_rare = np.isin(cover, [3, 4, 5, 6, 7]).astype(np.int64)
    neg_vd_cnt = int(np.sum(raw10[:, 4] < 0))
    hs3_zero_cnt = int(np.sum(raw10[:, 8] == 0))

    # Build Medallion SQLite warehouse
    results_dir = root / RESULTS_DIR
    results_dir.mkdir(parents=True, exist_ok=True)
    db_path = results_dir / WAREHOUSE_FILENAME
    if db_path.exists():
        db_path.unlink()

    con = sqlite3.connect(db_path)
    cur = con.cursor()
    cur.executescript(
        """
        PRAGMA journal_mode=OFF;
        PRAGMA synchronous=OFF;
        CREATE TABLE bronze_gis_cells (
            cell_id INTEGER PRIMARY KEY,
            elevation INTEGER,
            aspect INTEGER,
            slope INTEGER,
            hd_hydro INTEGER,
            vd_hydro INTEGER,
            hd_road INTEGER,
            hs_9am INTEGER,
            hs_noon INTEGER,
            hs_3pm INTEGER,
            hd_fire INTEGER,
            wilderness_id INTEGER,
            soil_type_id INTEGER,
            cover_type INTEGER,
            is_rare_ecosystem INTEGER
        );
        CREATE TABLE silver_gis_audit (
            wilderness_id INTEGER PRIMARY KEY,
            wilderness_name TEXT,
            cells INTEGER,
            rare_cells INTEGER,
            rare_pct REAL,
            mean_elevation REAL,
            hs3_zero_cells INTEGER,
            neg_vd_hydro_cells INTEGER,
            active_soil_types INTEGER
        );
        CREATE TABLE gold_split_summary (
            split_name TEXT PRIMARY KEY,
            rows INTEGER,
            rare_cells INTEGER,
            rare_pct REAL
        );
        """
    )

    chunk_size = 50_000
    for start in range(0, n_rows, chunk_size):
        end = min(n_rows, start + chunk_size)
        batch = [
            (
                i + 1,
                int(raw10[i, 0]),
                int(raw10[i, 1]),
                int(raw10[i, 2]),
                int(raw10[i, 3]),
                int(raw10[i, 4]),
                int(raw10[i, 5]),
                int(raw10[i, 6]),
                int(raw10[i, 7]),
                int(raw10[i, 8]),
                int(raw10[i, 9]),
                int(wa_id[i]),
                int(soil_id[i]),
                int(cover[i]),
                int(y_rare[i]),
            )
            for i in range(start, end)
        ]
        cur.executemany("INSERT INTO bronze_gis_cells VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", batch)

    # Silver audit summary per wilderness
    wilderness_summary = []
    for wid in (1, 2, 3, 4):
        m = wa_id == wid
        w_cells = int(np.sum(m))
        w_rare = int(np.sum(y_rare[m]))
        w_elev = float(np.mean(raw10[m, 0]))
        w_hs0 = int(np.sum(raw10[m, 8] == 0))
        w_nvd = int(np.sum(raw10[m, 4] < 0))
        w_soils = int(np.sum(soil_onehot[m].sum(axis=0) > 0))
        rec = (wid, WILDERNESS_NAMES[wid], w_cells, w_rare, round(w_rare / w_cells * 100.0, 2), round(w_elev, 1), w_hs0, w_nvd, w_soils)
        cur.execute("INSERT INTO silver_gis_audit VALUES (?,?,?,?,?,?,?,?,?)", rec)
        wilderness_summary.append(
            {
                "wilderness_id": wid,
                "name": WILDERNESS_NAMES[wid],
                "cells": w_cells,
                "rare_cells": w_rare,
                "rare_pct": rec[4],
                "mean_elevation": rec[5],
                "hs3_zero_cells": w_hs0,
                "neg_vd_hydro_cells": w_nvd,
                "active_soil_types": w_soils,
            }
        )

    # Deterministic splits
    tr_idx, ca_idx, te_idx = _stratified_split_indices(y_rare, (0.60, 0.20, 0.20), SEED)
    src_pool = np.where(np.isin(wa_id, [1, 3]))[0]
    wa2_pool = np.where(wa_id == 2)[0]
    wa4_pool = np.where(wa_id == 4)[0]

    src_tr_rel, src_ca_rel, _ = _stratified_split_indices(y_rare[src_pool], (0.80, 0.20, 0.0), SEED + 1)
    src_tr_idx = src_pool[src_tr_rel]
    src_ca_idx = src_pool[src_ca_rel]
    wa2_cal_idx, wa2_ev_idx = _stratified_take_k(y_rare, wa2_pool, 1000, SEED + 2)
    wa4_cal_idx, wa4_ev_idx = _stratified_take_k(y_rare, wa4_pool, 1000, SEED + 3)

    split_meta = [
        ("in_domain_train", tr_idx),
        ("in_domain_cal", ca_idx),
        ("in_domain_test", te_idx),
        ("lwo_source_train_wa13", src_tr_idx),
        ("lwo_source_cal_wa13", src_ca_idx),
        ("lwo_wa2_neota_cal", wa2_cal_idx),
        ("lwo_wa2_neota_eval", wa2_ev_idx),
        ("lwo_wa4_cache_cal", wa4_cal_idx),
        ("lwo_wa4_cache_eval", wa4_ev_idx),
    ]
    for sname, sidx in split_meta:
        rc = int(np.sum(y_rare[sidx]))
        cur.execute("INSERT INTO gold_split_summary VALUES (?,?,?,?)", (sname, int(len(sidx)), rc, round(rc / max(1, len(sidx)) * 100.0, 2)))
    con.commit()

    # 8 Automated SQL assertions
    sql_total = cur.execute("SELECT COUNT(*) FROM bronze_gis_cells").fetchone()[0]
    sql_species = cur.execute("SELECT COUNT(DISTINCT cover_type) FROM bronze_gis_cells").fetchone()[0]
    sql_rare = cur.execute("SELECT SUM(is_rare_ecosystem) FROM bronze_gis_cells").fetchone()[0]
    sql_cotton = cur.execute("SELECT COUNT(*) FROM bronze_gis_cells WHERE cover_type = 4").fetchone()[0]
    sql_nvd = cur.execute("SELECT COUNT(*) FROM bronze_gis_cells WHERE vd_hydro < 0").fetchone()[0]
    sql_hs0 = cur.execute("SELECT COUNT(*) FROM bronze_gis_cells WHERE hs_3pm = 0").fetchone()[0]
    con.close()

    shared_wa = int(len(set(wa_id[src_pool].tolist()) & set(np.concatenate([wa_id[wa2_pool], wa_id[wa4_pool]]).tolist())))

    assertions = [
        {"name": "bronze_gis_cells_581012", "value": int(sql_total), "passed": sql_total == 581_012},
        {"name": "wilderness_onehot_mutex_100pct", "value": f"{wa_mutex_viol} violations", "passed": wa_mutex_viol == 0},
        {"name": "soil_onehot_mutex_100pct", "value": f"{soil_mutex_viol} violations", "passed": soil_mutex_viol == 0},
        {"name": "seven_cover_types_present", "value": int(sql_species), "passed": sql_species == 7},
        {"name": "negative_vertical_hydrology_physics", "value": int(sql_nvd), "passed": sql_nvd > 50_000},
        {"name": "hillshade_3pm_zero_shadow_flagged", "value": int(sql_hs0), "passed": sql_hs0 > 1_000},
        {"name": "rare_ecosystem_count_85871", "value": f"{int(sql_rare)} (Cottonwood={int(sql_cotton)})", "passed": sql_rare == 85_871 and sql_cotton == 2_747},
        {"name": "spatial_lwo_zero_wilderness_overlap", "value": f"{shared_wa} shared", "passed": shared_wa == 0},
    ]

    species_summary = []
    for sp in range(1, 8):
        m = cover == sp
        cnt = int(np.sum(m))
        species_summary.append(
            {
                "cover_type": sp,
                "name": SPECIES_NAMES[sp],
                "cells": cnt,
                "pct": round(cnt / n_rows * 100.0, 2),
                "is_rare": sp in (3, 4, 5, 6, 7),
                "mean_elevation": round(float(np.mean(raw10[m, 0])), 1),
            }
        )

    X_phys = _engineer_physics(raw10)
    X_soil58 = np.hstack([X_phys, soil_onehot.astype(np.float64)])
    elev_bands = _elev_band_arr(raw10[:, 0])

    # Unseen soil types count in targets
    src_soil_present = soil_onehot[src_pool].sum(axis=0) > 0
    wa2_only_soils = int(np.sum((soil_onehot[wa2_pool].sum(axis=0) > 0) & (~src_soil_present)))
    wa4_only_soils = int(np.sum((soil_onehot[wa4_pool].sum(axis=0) > 0) & (~src_soil_present)))

    summary = {
        "bronze_total_cells": n_rows,
        "zip_member": member_name,
        "zip_sha256": zip_sha256,
        "zip_bytes": int(zip_bytes),
        "rare_ecosystem_cells": int(sql_rare),
        "rare_ecosystem_pct": round(float(sql_rare / n_rows * 100.0), 2),
        "dominant_conifer_cells": int(n_rows - sql_rare),
        "neg_vd_hydro_cells": int(sql_nvd),
        "hs3_zero_shadow_cells": int(sql_hs0),
        "wa2_unseen_soil_types": wa2_only_soils,
        "wa4_unseen_soil_types": wa4_only_soils,
        "physics_features": list(PHYSICS_FEATURES),
        "species_summary": species_summary,
        "wilderness_summary": wilderness_summary,
        "elevation_bands": [b[0] for b in ELEVATION_BANDS],
        "splits": {sname: int(len(sidx)) for sname, sidx in split_meta},
    }

    return {
        "summary": summary,
        "sql_assertions": assertions,
        "arrays": {
            "X_phys": X_phys,
            "X_soil58": X_soil58,
            "y": y_rare,
            "cover": cover,
            "wa_id": wa_id,
            "elev_band": elev_bands,
            "tr_idx": tr_idx,
            "ca_idx": ca_idx,
            "te_idx": te_idx,
            "src_tr_idx": src_tr_idx,
            "src_ca_idx": src_ca_idx,
            "wa2_cal_idx": wa2_cal_idx,
            "wa2_ev_idx": wa2_ev_idx,
            "wa4_cal_idx": wa4_cal_idx,
            "wa4_ev_idx": wa4_ev_idx,
        },
        "warehouse_path": str(db_path),
    }
