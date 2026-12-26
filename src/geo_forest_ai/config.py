"""Shared constants, feature schemas, and illustrative monitoring tariffs."""

from __future__ import annotations

PLATFORM_NAME = "geo-forest-ecosystem-conformal-ops-platform"
VERSION = "1.0.0"
AUTHOR = "Alejandro Montejo de Luna"

DATASET_NAME = "UCI #31 Covertype"
DATASET_DOI = "10.24432/C50K5N"
DATASET_URL = "https://archive.ics.uci.edu/static/public/31/covertype.zip"

RAW_DIR = "data/raw"
RAW_ZIP_FILENAME = "covertype_uci31.zip"
RESULTS_DIR = "results"
ASSETS_DIR = "assets"
DOCS_DIR = "docs"
EXAMPLES_DIR = "examples"

WAREHOUSE_FILENAME = "geo_forest_warehouse.sqlite"
LEDGER_FILENAME = "audit_ledger.sqlite"
METRICS_FILENAME = "metrics.json"
SERVING_MODEL_FILENAME = "serving_model.json"
DOSSIER_FILENAME = "biodiversity_gis_governance_dossier.md"

SEED = 2026
CONFORMAL_ALPHA = 0.05  # target 95%

SPECIES_NAMES = {
    1: "Spruce/Fir",
    2: "Lodgepole Pine",
    3: "Ponderosa Pine",
    4: "Cottonwood/Willow",
    5: "Aspen",
    6: "Douglas-fir",
    7: "Krummholz",
}

WILDERNESS_NAMES = {
    1: "Rawah",
    2: "Neota",
    3: "Comanche Peak",
    4: "Cache la Poudre",
}

ELEVATION_BANDS = [
    ("<2600m", 0.0, 2600.0),
    ("2600-2900m", 2600.0, 2900.0),
    ("2900-3150m", 2900.0, 3150.0),
    (">3150m", 3150.0, 1e9),
]

RAW_TOPO_FEATURES = [
    "Elevation",
    "Aspect",
    "Slope",
    "Horizontal_Distance_To_Hydrology",
    "Vertical_Distance_To_Hydrology",
    "Horizontal_Distance_To_Roadways",
    "Hillshade_9am",
    "Hillshade_Noon",
    "Hillshade_3pm",
    "Horizontal_Distance_To_Fire_Points",
]

PHYSICS_FEATURES = RAW_TOPO_FEATURES + [
    "euclid_dist_hydro",
    "aspect_sin",
    "aspect_cos",
    "water_table_elev",
    "hillshade_mean",
    "hillshade_range_9_3",
    "road_fire_ratio",
    "hydro_below_stream_flag",
]

# Illustrative EU Nature Restoration / Forestry Survey cost matrix (25:1)
COST_FP_EUR = 18.0
COST_FN_EUR = 450.0
COST_HITL_DRONE_EUR = 4.0
HITL_CATCH_RATE = 0.80
HITL_FP_CONFIRM_RATE = 0.20
BAYES_THRESHOLD = COST_FP_EUR / (COST_FP_EUR + COST_FN_EUR)  # 0.03846
