"""Generate three 180-dpi 4-panel Matplotlib charts for UCI #31 Covertype GIS."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

NAVY = "#0F172A"
SLATE = "#334155"
MUTED = "#64748B"
BLUE = "#2563EB"
TEAL = "#0D9488"
AMBER = "#D97706"
CRIMSON = "#DC2626"
PURPLE = "#7C3AED"
BG = "#F8FAFC"
GRID = "#E2E8F0"

plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 9.2,
        "axes.titlesize": 10.4,
        "axes.titleweight": "bold",
        "axes.edgecolor": "#CBD5E1",
        "axes.linewidth": 0.8,
        "figure.facecolor": "#FFFFFF",
        "axes.facecolor": BG,
        "grid.color": GRID,
        "grid.linewidth": 0.7,
    }
)


def _footer(fig: plt.Figure, text: str) -> None:
    fig.text(0.5, 0.012, text, ha="center", va="bottom", fontsize=7.8, color=MUTED)


def _chart1_leakage_and_cost(metrics: dict[str, Any], out_path: Path) -> None:
    ds = metrics["dataset"]
    m = metrics["benchmark"]["models"]
    ec = metrics["economics"]["policies"]
    sw = metrics["economics"]["threshold_sweep"]

    fig, axes = plt.subplots(2, 2, figsize=(13.8, 8.7))
    fig.suptitle(
        "GIS Forestal (581k celdas): Ecosistemas Raros, Benchmark y Coste 25:1",
        fontsize=14,
        fontweight="bold",
        color=NAVY,
        y=0.97,
    )
    fig.text(
        0.5,
        0.935,
        "UCI #31 Covertype (581,012 celdas USFS 30m×30m · 0 filas sintéticas) · Tarifas de monitorización ilustrativas (€18 FP / €450 FN)",
        ha="center",
        fontsize=9.1,
        color=SLATE,
    )

    # Panel A: 7-species distribution
    ax = axes[0, 0]
    sp = ds["species_summary"]
    ys = np.arange(len(sp))
    vals = [r["cells"] / 1000.0 for r in sp]
    cols = [TEAL if r["is_rare"] else SLATE for r in sp]
    bars = ax.barh(ys, vals, color=cols, height=0.64)
    mx = max(vals)
    for b, r in zip(bars, sp):
        v = b.get_width()
        ax.text(v + mx * 0.015, b.get_y() + b.get_height() / 2, f"{v:.1f}k ({r['pct']:.1f}%)", va="center", fontsize=7.5, fontweight="bold", color=NAVY)
    ax.set_yticks(ys)
    ax.set_yticklabels([f"{r['name']} {'*' if r['is_rare'] else ''}" for r in sp], fontsize=8.0)
    ax.invert_yaxis()
    ax.set_xlim(0, mx * 1.32)
    ax.set_xlabel("Miles de celdas 30m×30m (*ecosistema raro y=1)")
    ax.set_title(f"A. Distribución de 7 especies (y=1: {ds['rare_ecosystem_pct']:.1f}%)")
    ax.grid(axis="x", alpha=0.8)
    ax.set_axisbelow(True)

    # Panel B: 6-model benchmark (in-domain test)
    ax = axes[0, 1]
    order = [
        ("elevation_only_baseline", "Elev.\nsolo"),
        ("topo_10raw_irls", "10 GIS\nIRLS"),
        ("topo_physics_18feat_irls", "18 Fís.\nIRLS"),
        ("topo_physics_18feat_gbt_platt", "18 Fís.\nGBT+Platt"),
        ("topo_physics_18feat_gbt_pava", "18 Fís.\nGBT+PAVA"),
        ("full_soil58_gbt_platt", "58 +Suelo\nGBT+Platt"),
    ]
    x = np.arange(len(order))
    w = 0.36
    rocs = [m[k]["roc_auc"] for k, _ in order]
    prs = [m[k]["pr_auc"] for k, _ in order]
    b1 = ax.bar(x - w / 2, rocs, w, color=[SLATE, BLUE, BLUE, TEAL, PURPLE, CRIMSON], label="ROC-AUC")
    b2 = ax.bar(x + w / 2, prs, w, color="#94A3B8", alpha=0.88, label="PR-AUC")
    for b, v in zip(b1, rocs):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.015, f"{v:.3f}", ha="center", fontsize=6.9, fontweight="bold", color=NAVY)
    for b, v in zip(b2, prs):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.015, f"{v:.3f}", ha="center", fontsize=6.7, color=SLATE)
    ax.set_xticks(x)
    ax.set_xticklabels([l for _, l in order], fontsize=7.6)
    ax.set_ylim(0, 1.24)
    ax.grid(axis="y", alpha=0.8)
    ax.set_axisbelow(True)
    ax.set_ylabel("Puntuación (test 116,203 celdas)")
    ax.set_title("B. Benchmark estratificado (in-domain)")
    ax.legend(loc="upper center", ncol=2, fontsize=7.8, frameon=True, facecolor="#FFFFFF")

    # Panel C: Illustrative 25:1 monitoring cost (EUR millions)
    ax = axes[1, 0]
    p_ord = [
        ("no_monitoring", "Sin monitorización"),
        ("survey_all_cells", "Inspeccionar todo"),
        ("gbt_thr_050", "GBT umbral 0.50"),
        ("elevation_bayes", "Elevación Bayes"),
        ("irls_bayes_optimal", "IRLS Bayes 0.0385"),
        ("gbt_bayes_optimal", "GBT Bayes 0.0385"),
        ("mondrian_hitl_drone", "Mondrian + dron*"),
    ]
    yp = np.arange(len(p_ord))
    vals_c = [ec[k]["total_cost_eur"] / 1e6 for k, _ in p_ord]
    max_vc = max(vals_c)
    bars_c = ax.barh(yp, vals_c, color=[CRIMSON, SLATE, AMBER, "#64748B", BLUE, PURPLE, TEAL], height=0.62)
    for b, (k, _) in zip(bars_c, p_ord):
        v = b.get_width()
        cr = ec[k]["catch_rate_pct"]
        ax.text(v + max_vc * 0.015, b.get_y() + b.get_height() / 2, f"€{v:.2f}M ({cr:.1f}%)", va="center", fontsize=7.3, fontweight="bold", color=NAVY)
    ax.set_yticks(yp)
    ax.set_yticklabels([l for _, l in p_ord], fontsize=8.0)
    ax.invert_yaxis()
    ax.set_xlim(0, max_vc * 1.38)
    ax.set_xlabel("Coste ilustrativo (€ millones · *dron €4)")
    ax.set_title("C. Coste ilustrativo 25:1 y % captura ecosistemas")
    ax.grid(axis="x", alpha=0.8)
    ax.set_axisbelow(True)

    # Panel D: Threshold sweep
    ax = axes[1, 1]
    thrs = [r["threshold"] for r in sw]
    cs = [r["total_cost_eur"] / 1e6 for r in sw]
    cat = [r["catch_rate_pct"] for r in sw]
    ax.plot(thrs, cs, marker="o", linewidth=2.1, markersize=4.5, color=BLUE, label="Coste (€M)")
    ax.axvline(metrics["economics"]["assumptions"]["bayes_threshold"], color=TEAL, linestyle="--", linewidth=1.4, label="Bayes 0.0385")
    ax.set_xlabel("Umbral de probabilidad (ecosistema raro)")
    ax.set_ylabel("Coste ilustrativo (€ millones)", color=BLUE)
    ax.tick_params(axis="y", labelcolor=BLUE)
    ax.set_ylim(0, max(cs) * 1.28)
    ax.grid(True, alpha=0.8)
    ax2 = ax.twinx()
    ax2.plot(thrs, cat, marker="s", linewidth=1.7, linestyle="-.", markersize=4.0, color=CRIMSON, label="Captura (%)")
    ax2.set_ylabel("Captura ecosistemas raros (%)", color=CRIMSON)
    ax2.tick_params(axis="y", labelcolor=CRIMSON)
    ax2.set_ylim(0, 118)
    ax.set_title("D. Trampa del umbral 0.50 frente al óptimo Bayes")
    h1, l1 = ax.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, loc="upper center", ncol=3, fontsize=7.4, frameon=True, facecolor="#FFFFFF")

    _footer(fig, "Autor: Alejandro Montejo de Luna · geo-forest-ecosystem-conformal-ops-platform v1.0.0 · UCI #31 (DOI: 10.24432/C50K5N)")
    plt.tight_layout(rect=[0, 0.03, 1, 0.92])
    fig.savefig(out_path, dpi=180)
    plt.close(fig)


def _chart2_conformal_and_shift(metrics: dict[str, Any], out_path: Path) -> None:
    bm = metrics["benchmark"]
    cal = bm["calibration_curves"]
    cm, cd = bm["conformal"]["marginal"], bm["conformal"]["mondrian"]
    sp_cf = bm["conformal"]["by_species"]
    sh = bm["spatial_shift_lwo"]["physics_18_gbt"]
    sh58 = bm["spatial_shift_lwo"]["full_soil58_gbt"]

    fig, axes = plt.subplots(2, 2, figsize=(13.8, 8.7))
    fig.suptitle(
        "Calibración, Mondrian 95%, Transferencia Espacial y Cobertura por Especie",
        fontsize=14,
        fontweight="bold",
        color=NAVY,
        y=0.97,
    )
    fig.text(
        0.5,
        0.935,
        "Leave-Wilderness-Out real: WA1+WA3 → WA2 Neota y WA4 Cache la Poudre · Objetivo conformal 95% (α=0.05)",
        ha="center",
        fontsize=9.1,
        color=SLATE,
    )

    # Panel A: Reliability curve (uniform bins)
    ax = axes[0, 0]
    ax.plot([0, 1], [0, 1], "--", color="#94A3B8", linewidth=1.2, label="Perfecta")
    for key, lbl, clr, mk in (
        ("topo_physics_18feat_gbt_raw", "GBT bruto", AMBER, "^"),
        ("topo_physics_18feat_gbt_platt", "GBT + Platt", TEAL, "o"),
        ("topo_physics_18feat_gbt_pava", "GBT + PAVA", BLUE, "s"),
    ):
        short = key.split("_")[-1]
        pts = cal[short]
        ax.plot([p["mean_pred"] for p in pts], [p["empirical_rate"] for p in pts], marker=mk, linewidth=2.0, markersize=4.8, color=clr, label=f"{lbl} (ECE {bm['models'][key]['ece']:.4f})")
    ax.set_xlim(-0.02, 1.02)
    ax.set_ylim(-0.02, 1.12)
    ax.grid(True, alpha=0.8)
    ax.set_xlabel("Probabilidad predicha media (bins uniformes)")
    ax.set_ylabel("Frecuencia empírica (ecosistema raro)")
    ax.set_title("A. Diagrama de fiabilidad (bins uniformes)")
    ax.legend(loc="upper left", fontsize=7.6, frameon=True, facecolor="#FFFFFF")

    # Panel B: Marginal vs Mondrian (95% target)
    ax = axes[0, 1]
    groups = ["Global", "Clase y=0\n(dominante)", "Clase y=1\n(raro)", "Abstención\nHITL (%)"]
    mv = [cm["marginal_coverage"] * 100, cm["coverage_y0"] * 100, cm["coverage_y1"] * 100, cm["abstain_hitl_pct"]]
    dv = [cd["marginal_coverage"] * 100, cd["coverage_y0"] * 100, cd["coverage_y1"] * 100, cd["abstain_hitl_pct"]]
    xg = np.arange(4)
    w = 0.36
    b1 = ax.bar(xg - w / 2, mv, w, color=SLATE, label="Marginal")
    b2 = ax.bar(xg + w / 2, dv, w, color=TEAL, label="Mondrian")
    ax.axhline(95.0, color=CRIMSON, linestyle="--", linewidth=1.2, label="Objetivo 95%")
    for bars_g in (b1, b2):
        for b in bars_g:
            v = b.get_height()
            if 87.0 <= v <= 99.0:
                ax.text(b.get_x() + b.get_width() / 2, v - 3.5, f"{v:.1f}%", ha="center", va="top", fontsize=7.3, fontweight="bold", color="#FFFFFF")
            else:
                ax.text(
                    b.get_x() + b.get_width() / 2,
                    v + 2.0,
                    f"{v:.1f}%",
                    ha="center",
                    va="bottom",
                    fontsize=7.3,
                    fontweight="bold",
                    color=NAVY,
                    bbox={"facecolor": "#FFFFFF", "edgecolor": "none", "alpha": 0.88, "pad": 0.8},
                )
    ax.set_xticks(xg)
    ax.set_xticklabels(groups, fontsize=8.3)
    ax.set_ylim(0, 128)
    ax.set_ylabel("Porcentaje (%)")
    ax.set_title("B. Cobertura Conformal: Marginal vs Mondrian (α=0.05)")
    ax.legend(loc="upper center", ncol=3, fontsize=7.7, frameon=True, facecolor="#FFFFFF")
    ax.grid(axis="y", alpha=0.8)
    ax.set_axisbelow(True)

    # Panel C: Spatial Block Transfer (Leave-Wilderness-Out ROC: Phys18 vs Soil58)
    ax = axes[1, 0]
    cats = ["Origen\n(WA1+WA3)", "Neota no vista\n(WA2)", "Cache la Poudre\nno vista (WA4)"]
    r18 = [sh["source_in_domain"]["roc_auc"], sh["unseen_wa2_neota"]["raw"]["roc_auc"], sh["unseen_wa4_cache_la_poudre"]["raw"]["roc_auc"]]
    r58 = [sh58["source_in_domain"]["roc_auc"], sh58["unseen_wa2_neota"]["raw"]["roc_auc"], sh58["unseen_wa4_cache_la_poudre"]["raw"]["roc_auc"]]
    xc = np.arange(3)
    b1 = ax.bar(xc - 0.18, r18, 0.34, color=TEAL, label="Física 18 (GBT)")
    b2 = ax.bar(xc + 0.18, r58, 0.34, color=CRIMSON, alpha=0.82, label="58 +Suelos (GBT)")
    for b, v in zip(b1, r18):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.018, f"{v:.3f}", ha="center", fontsize=7.8, fontweight="bold", color=NAVY)
    for b, v in zip(b2, r58):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.018, f"{v:.3f}", ha="center", fontsize=7.8, fontweight="bold", color=CRIMSON)
    ax.set_xticks(xc)
    ax.set_xticklabels(cats, fontsize=8.1)
    ax.set_ylim(0.0, 1.18)
    ax.set_ylabel("ROC-AUC")
    ax.set_title("C. Transferencia espacial (Leave-Wilderness-Out)")
    ax.legend(loc="upper right", fontsize=7.6, frameon=True, facecolor="#FFFFFF")
    ax.grid(axis="y", alpha=0.8)
    ax.set_axisbelow(True)

    # Panel D: Mondrian coverage across all 7 real species
    ax = axes[1, 1]
    yn = np.arange(len(sp_cf))
    cv = [r["mondrian_coverage_pct"] for r in sp_cf]
    cols = [TEAL if r["is_rare"] else SLATE for r in sp_cf]
    bars = ax.barh(yn, cv, color=cols, height=0.62)
    ax.axvline(95.0, color=CRIMSON, linestyle="--", linewidth=1.2, label="Objetivo 95%")
    for b, v in zip(bars, cv):
        if v >= 85.0:
            ax.text(v - 2.0, b.get_y() + b.get_height() / 2, f"{v:.1f}%", va="center", ha="right", fontsize=7.4, fontweight="bold", color="#FFFFFF")
        else:
            ax.text(v + 1.5, b.get_y() + b.get_height() / 2, f"{v:.1f}%", va="center", ha="left", fontsize=7.4, fontweight="bold", color=NAVY)
    ax.set_yticks(yn)
    ax.set_yticklabels([r["name"] for r in sp_cf], fontsize=8.0)
    ax.set_ylim(7.2, -0.65)
    ax.set_xlim(0, 114)
    ax.set_xlabel("Cobertura Mondrian en test (%)")
    ax.set_title("D. Cobertura conformal real por especie (7 clases)")
    ax.legend(loc="lower center", fontsize=7.5, frameon=True, facecolor="#FFFFFF")
    ax.grid(axis="x", alpha=0.8)
    ax.set_axisbelow(True)

    _footer(fig, "Autor: Alejandro Montejo de Luna · geo-forest-ecosystem-conformal-ops-platform v1.0.0 · Datos 100% reales UCI #31")
    plt.tight_layout(rect=[0, 0.03, 1, 0.92])
    fig.savefig(out_path, dpi=180)
    plt.close(fig)


def _chart3_equity_and_explain(metrics: dict[str, Any], out_path: Path) -> None:
    eq = metrics["equity"]
    ex = metrics["explainability"]
    case = ex["real_rare_cell_case"]

    fig, axes = plt.subplots(2, 2, figsize=(13.8, 8.7))
    fig.suptitle(
        "Equidad Territorial por Área Silvestre, Altitud y Explicabilidad GIS",
        fontsize=14,
        fontweight="bold",
        color=NAVY,
        y=0.976,
    )
    fig.text(
        0.5,
        0.928,
        f"Áreas silvestres WA1–WA4: ΔFPR {eq['raw_delta_fpr_pp']:.2f} pp ({eq['raw_verdict']}) → Equal-FPR {eq['mit_delta_fpr_pp']:.2f} pp ({eq['mit_verdict']})",
        ha="center",
        fontsize=9.1,
        color=SLATE,
    )

    # Panel A: Wilderness FPR before vs after Equal-FPR
    ax = axes[0, 0]
    was = eq["by_wilderness"]
    xw = np.arange(len(was))
    w = 0.36
    rf = [r["raw_fpr_pct"] for r in was]
    mf = [r["mit_fpr_pct"] for r in was]
    b1 = ax.bar(xw - w / 2, rf, w, color=CRIMSON, alpha=0.85, label="FPR Bayes global")
    b2 = ax.bar(xw + w / 2, mf, w, color=TEAL, label="FPR Equal-FPR (cal)")
    for b, v in zip(b1, rf):
        ax.text(b.get_x() + b.get_width() / 2, v + 1.8, f"{v:.1f}%", ha="center", fontsize=7.5, fontweight="bold", color=NAVY)
    for b, v in zip(b2, mf):
        ax.text(b.get_x() + b.get_width() / 2, v + 1.8, f"{v:.1f}%", ha="center", fontsize=7.5, fontweight="bold", color=NAVY)
    ax.set_xticks(xw)
    ax.set_xticklabels([r["name"] for r in was], fontsize=8.0)
    ax.set_ylim(0, max(max(rf + mf) * 1.28, 35.0))
    ax.set_ylabel("Falsos positivos (%)")
    ax.set_title("A. Falsos positivos por Área Silvestre (WA1–WA4)")
    ax.legend(loc="upper center", ncol=2, fontsize=7.7, frameon=True, facecolor="#FFFFFF")
    ax.grid(axis="y", alpha=0.8)
    ax.set_axisbelow(True)

    # Panel B: Elevation-band TPR/FPR/rare %
    ax = axes[0, 1]
    eb = eq["by_elevation_band"]
    xe = np.arange(len(eb))
    w2 = 0.25
    b1 = ax.bar(xe - w2, [r["tpr_pct"] for r in eb], w2, color=TEAL, label="TPR (%)")
    b2 = ax.bar(xe, [r["fpr_pct"] for r in eb], w2, color=AMBER, label="FPR (%)")
    b3 = ax.bar(xe + w2, [r["rare_pct"] for r in eb], w2, color=BLUE, label="% raro")
    for bg in (b1, b2, b3):
        for b in bg:
            v = b.get_height()
            ax.text(b.get_x() + b.get_width() / 2, v + 1.6, f"{v:.0f}%", ha="center", fontsize=7.0, fontweight="bold", color=NAVY)
    ax.set_xticks(xe)
    ax.set_xticklabels([r["band"] for r in eb], fontsize=8.1)
    ax.set_ylim(0, 122)
    ax.set_ylabel("Porcentaje (%)")
    ax.set_title("B. Desempeño según banda de altitud (m)")
    ax.legend(loc="upper center", ncol=3, fontsize=7.5, frameon=True, facecolor="#FFFFFF")
    ax.grid(axis="y", alpha=0.8)
    ax.set_axisbelow(True)

    # Panel C: Top-12 permutation importance
    ax = axes[1, 0]
    p12 = ex["permutation_top12"]
    yp = np.arange(len(p12))
    drops = [r["roc_auc_drop"] for r in p12]
    mx_d = max(max(drops), 1e-4)
    bars = ax.barh(yp, drops, color=BLUE, height=0.64)
    for b, v in zip(bars, drops):
        ax.text(v + mx_d * 0.02, b.get_y() + b.get_height() / 2, f"{v:.4f}", va="center", fontsize=7.2, color=NAVY)
    ax.set_yticks(yp)
    ax.set_yticklabels([r["feature"] for r in p12], fontsize=7.3)
    ax.invert_yaxis()
    ax.set_xlim(0, mx_d * 1.28)
    ax.set_xlabel("Caída de ROC-AUC al permutar variable")
    ax.set_title(f"C. Top-12 importancia por permutación (n={ex['sample_size']:,})")
    ax.grid(axis="x", alpha=0.8)
    ax.set_axisbelow(True)

    # Panel D: Exact IRLS log-odds waterfall for real rare-ecosystem cell
    ax = axes[1, 1]
    wf = case["waterfall_top10"]
    yw = np.arange(len(wf))
    lvs = [r["log_odds"] for r in wf]
    mx_w = max(max(abs(v) for v in lvs), 0.1)
    wcols = [TEAL if v >= 0 else CRIMSON for v in lvs]
    bars = ax.barh(yw, lvs, color=wcols, height=0.62)
    ax.axvline(0.0, color=NAVY, linewidth=0.9)
    for b, v in zip(bars, lvs):
        ha = "left" if v >= 0 else "right"
        off = mx_w * 0.025 if v >= 0 else -mx_w * 0.025
        ax.text(v + off, b.get_y() + b.get_height() / 2, f"{v:+.2f}", va="center", ha=ha, fontsize=7.2, fontweight="bold", color=NAVY)
    short_map = {
        "Horizontal_Distance_To_Hydrology": "HD_Hydro",
        "Vertical_Distance_To_Hydrology": "VD_Hydro",
        "Horizontal_Distance_To_Roadways": "HD_Road",
        "Horizontal_Distance_To_Fire_Points": "HD_Fire",
    }
    ax.set_yticks(yw)
    ax.set_yticklabels([f"{short_map.get(r['feature'], r['feature'])} ({r['raw_value']:.0f})" for r in wf], fontsize=7.4)
    ax.invert_yaxis()
    ax.set_xlim(-mx_w * 1.38, mx_w * 1.38)
    ax.set_xlabel("Contribución log-odds (+ ecosistema raro)")
    ax.set_title(f"D. Caso real: {case['species_name']} ({case['wilderness_name']}, P={case['gbt_platt_prob']*100:.1f}%)")
    ax.grid(axis="x", alpha=0.8)
    ax.set_axisbelow(True)

    _footer(fig, "Autor: Alejandro Montejo de Luna · geo-forest-ecosystem-conformal-ops-platform v1.0.0 · Atribución exacta IRLS sobre UCI #31")
    plt.tight_layout(rect=[0, 0.03, 1, 0.92])
    fig.savefig(out_path, dpi=180)
    plt.close(fig)


def generate_all_charts(metrics: dict[str, Any], assets_dir: Path) -> list[str]:
    assets_dir.mkdir(parents=True, exist_ok=True)
    c1 = "geo_forest_leakage_and_cost.png"
    c2 = "geo_conformal_and_spatial_shift.png"
    c3 = "geo_equity_and_explain.png"
    _chart1_leakage_and_cost(metrics, assets_dir / c1)
    _chart2_conformal_and_shift(metrics, assets_dir / c2)
    _chart3_equity_and_explain(metrics, assets_dir / c3)
    return [c1, c2, c3]
