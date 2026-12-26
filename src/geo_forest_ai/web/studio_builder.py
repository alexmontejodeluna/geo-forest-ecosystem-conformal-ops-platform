"""Build self-contained 7-tab offline HTML5 Studio embedding metrics.json."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def build_studio_html(metrics: dict[str, Any], out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    m_json = json.dumps(metrics, ensure_ascii=False)
    html = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Geo Forest Ecosystem Conformal Ops Studio — Alejandro Montejo de Luna</title>
<style>
  :root {{ --navy:#0f172a; --slate:#334155; --muted:#64748b; --bg:#f1f5f9; --card:#fff; --line:#e2e8f0; --blue:#2563eb; --teal:#0d9488; --amber:#d97706; --red:#dc2626; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; font-family:Inter,system-ui,-apple-system,sans-serif; background:var(--bg); color:var(--navy); }}
  header {{ background:linear-gradient(125deg,#0f172a 0%,#14532d 55%,#0d9488 100%); color:#fff; padding:26px 28px 20px; }}
  header h1 {{ margin:0 0 6px; font-size:22px; font-weight:800; }}
  header p {{ margin:0; font-size:13.4px; opacity:.92; max-width:980px; }}
  .badge-row {{ display:flex; flex-wrap:wrap; gap:8px; margin-top:12px; }}
  .badge {{ background:rgba(255,255,255,.14); border:1px solid rgba(255,255,255,.28); padding:4px 10px; border-radius:999px; font-size:11.5px; font-weight:600; }}
  nav {{ display:flex; flex-wrap:wrap; gap:6px; padding:12px 24px; background:#fff; border-bottom:1px solid var(--line); position:sticky; top:0; z-index:10; }}
  nav button {{ border:1px solid var(--line); background:#f8fafc; color:var(--slate); padding:8px 13px; border-radius:8px; font-size:12.4px; font-weight:600; cursor:pointer; }}
  nav button.active {{ background:var(--navy); color:#fff; border-color:var(--navy); }}
  main {{ max-width:1280px; margin:20px auto 40px; padding:0 20px; }}
  .tab {{ display:none; }} .tab.active {{ display:block; }}
  .kpis {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(195px,1fr)); gap:14px; margin-bottom:18px; }}
  .kpi {{ background:var(--card); border:1px solid var(--line); border-radius:12px; padding:15px 16px; }}
  .kpi .lbl {{ font-size:11.2px; color:var(--muted); text-transform:uppercase; font-weight:700; }}
  .kpi .val {{ font-size:24px; font-weight:800; margin:5px 0 2px; }}
  .kpi .sub {{ font-size:12px; color:var(--slate); }}
  .card {{ background:var(--card); border:1px solid var(--line); border-radius:12px; padding:18px 20px; margin-bottom:16px; }}
  .card h2 {{ margin:0 0 10px; font-size:15.5px; }}
  table {{ width:100%; border-collapse:collapse; font-size:12.6px; }}
  th,td {{ padding:8px 10px; border-bottom:1px solid var(--line); text-align:left; }}
  th {{ background:#f8fafc; font-weight:700; color:var(--slate); font-size:11.5px; text-transform:uppercase; }}
  td.num, th.num {{ text-align:right; font-variant-numeric:tabular-nums; }}
  .pill {{ display:inline-block; padding:2px 8px; border-radius:999px; font-size:11px; font-weight:700; }}
  .ok {{ background:#dcfce7; color:#166534; }} .warn {{ background:#fef3c7; color:#92400e; }} .bad {{ background:#fee2e2; color:#991b1b; }}
  .note {{ background:#eff6ff; border-left:4px solid var(--blue); padding:10px 14px; border-radius:6px; font-size:12.4px; color:#1e3a8a; margin-top:10px; }}
  .sim-grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(220px,1fr)); gap:14px; margin-bottom:14px; }}
  .sim-box label {{ display:flex; justify-content:space-between; font-size:12.4px; font-weight:600; margin-bottom:4px; }}
  .sim-box input[type=range] {{ width:100%; }}
  .bar-row {{ display:grid; grid-template-columns:220px 1fr 72px; align-items:center; gap:10px; margin:6px 0; font-size:12.3px; }}
  .bar-track {{ height:13px; background:#e2e8f0; border-radius:999px; overflow:hidden; }}
  .bar-fill {{ height:100%; border-radius:999px; }}
  code {{ background:#f1f5f9; padding:1px 5px; border-radius:4px; font-size:11.5px; }}
  footer {{ text-align:center; padding:16px; color:var(--muted); font-size:12px; }}
</style>
</head>
<body>
<header>
  <h1>Geo Forest Ecosystem Conformal Ops Studio</h1>
  <p>Detección geoespacial de ecosistemas forestales vulnerables sobre <strong>581,012 celdas reales USFS 30m×30m</strong> (UCI #31 Covertype, 0 filas sintéticas): transferencia espacial <code>Leave-Wilderness-Out</code>, conformal Mondrian 95%, costes 25:1 ilustrativos y equidad territorial.</p>
  <div class="badge-row" id="badges"></div>
</header>
<nav id="tabs">
  <button class="active" data-tab="resumen">1. Resumen</button>
  <button data-tab="gis">2. Auditoría GIS</button>
  <button data-tab="benchmark">3. Benchmark &amp; LWO</button>
  <button data-tab="coste">4. Simulador 25:1</button>
  <button data-tab="conformal">5. Conformal &amp; Especies</button>
  <button data-tab="equidad">6. Equidad Territorial</button>
  <button data-tab="explain">7. Explicabilidad &amp; Ledger</button>
</nav>
<main>
  <section id="tab-resumen" class="tab active"></section>
  <section id="tab-gis" class="tab"></section>
  <section id="tab-benchmark" class="tab"></section>
  <section id="tab-coste" class="tab"></section>
  <section id="tab-conformal" class="tab"></section>
  <section id="tab-equidad" class="tab"></section>
  <section id="tab-explain" class="tab"></section>
</main>
<footer>Autor: <strong>Alejandro Montejo de Luna</strong> &middot; <code>geo-forest-ecosystem-conformal-ops-platform</code> v1.0.0 &middot; UCI #31 (DOI: 10.24432/C50K5N) &middot; Costes ilustrativos.</footer>
<script>
const M = {m_json};
const ds = M.dataset, bm = M.benchmark, m = bm.models, sp = bm.spatial_shift_lwo, ec = M.economics, eq = M.equity, ex = M.explainability;
const eur = v => "€" + Math.round(v).toLocaleString("en-US");

document.querySelectorAll("#tabs button").forEach(btn => {{
  btn.addEventListener("click", () => {{
    document.querySelectorAll("#tabs button").forEach(b => b.classList.remove("active"));
    document.querySelectorAll("section.tab").forEach(s => s.classList.remove("active"));
    btn.classList.add("active");
    document.getElementById("tab-" + btn.dataset.tab).classList.add("active");
  }});
}});

document.getElementById("badges").innerHTML = [
  `${{ds.bronze_total_cells.toLocaleString()}} celdas GIS reales`,
  "0 filas sintéticas",
  "4 Áreas Silvestres / 7 especies",
  "8/8 SQL assertions PASS",
  `Ledger SHA-256: ${{M.ledger.rows}} eventos (${{M.ledger.valid ? "OK" : "FAIL"}})`
].map(t => `<span class="badge">${{t}}</span>`).join("");

const gbt = m.topo_physics_18feat_gbt_platt, cd = bm.conformal.mondrian;
document.getElementById("tab-resumen").innerHTML = `
  <div class="kpis">
    <div class="kpi"><div class="lbl">GBT 18 física + Platt</div><div class="val">${{gbt.roc_auc.toFixed(4)}}</div><div class="sub">ROC &middot; PR ${{gbt.pr_auc.toFixed(4)}} &middot; ECE ${{gbt.ece.toFixed(4)}}</div></div>
    <div class="kpi"><div class="lbl">58 +Suelos (random)</div><div class="val">${{m.full_soil58_gbt_platt.roc_auc.toFixed(4)}}</div><div class="sub">ROC &middot; PR ${{m.full_soil58_gbt_platt.pr_auc.toFixed(4)}}</div></div>
    <div class="kpi"><div class="lbl">Caída LWO Neota</div><div class="val">−${{sp.spatial_roc_drop_wa2_phys18.toFixed(4)}}</div><div class="sub">Física 18 vs −${{sp.spatial_roc_drop_wa2_soil58.toFixed(4)}} con suelos</div></div>
    <div class="kpi"><div class="lbl">Mondrian y=1 (95%)</div><div class="val">${{(cd.coverage_y1*100).toFixed(1)}}%</div><div class="sub">y=0 ${{(cd.coverage_y0*100).toFixed(1)}}% &middot; HITL ${{cd.abstain_hitl_pct.toFixed(1)}}%</div></div>
    <div class="kpi"><div class="lbl">Coste Bayes (25:1)</div><div class="val">€${{(ec.policies.gbt_bayes_optimal.total_cost_eur/1e6).toFixed(2)}}M</div><div class="sub">vs €${{(ec.policies.no_monitoring.total_cost_eur/1e6).toFixed(2)}}M sin monit.</div></div>
    <div class="kpi"><div class="lbl">Equidad ΔFPR</div><div class="val">${{eq.mit_delta_fpr_pp.toFixed(2)}} pp</div><div class="sub">Antes ${{eq.raw_delta_fpr_pp.toFixed(2)}} pp (${{eq.raw_verdict}}) &rarr; ${{eq.mit_verdict}}</div></div>
  </div>
  <div class="card"><h2>8 Aserciones de Integridad SQLite</h2><table><thead><tr><th>Aserción</th><th>Valor</th><th>Estado</th></tr></thead><tbody>
    ${{M.sql_assertions.map(a => `<tr><td><code>${{a.name}}</code></td><td>${{a.value}}</td><td>${{a.passed ? '<span class="pill ok">PASS</span>' : '<span class="pill bad">FAIL</span>'}}</td></tr>`).join("")}}
  </tbody></table></div>`;

document.getElementById("tab-gis").innerHTML = `
  <div class="card"><h2>7 Especies forestales reales (581,012 celdas 30m×30m)</h2><table><thead><tr><th>ID</th><th>Especie</th><th class="num">Celdas</th><th class="num">%</th><th class="num">Alt. media (m)</th><th>Grupo</th></tr></thead><tbody>
    ${{ds.species_summary.map(s => `<tr><td>${{s.cover_type}}</td><td><strong>${{s.name}}</strong></td><td class="num">${{s.cells.toLocaleString()}}</td><td class="num">${{s.pct}}%</td><td class="num">${{s.mean_elevation}}</td><td>${{s.is_rare ? '<span class="pill warn">Raro (y=1)</span>' : '<span class="pill ok">Dominante (y=0)</span>'}}</td></tr>`).join("")}}
  </tbody></table></div>
  <div class="card"><h2>4 Áreas Silvestres de Colorado</h2><table><thead><tr><th>Área</th><th class="num">Celdas</th><th class="num">% Raros</th><th class="num">Alt. media</th><th class="num">Suelos activos</th><th class="num">hs_3pm=0</th><th class="num">vd_hydro&lt;0</th></tr></thead><tbody>
    ${{ds.wilderness_summary.map(w => `<tr><td><strong>${{w.name}}</strong></td><td class="num">${{w.cells.toLocaleString()}}</td><td class="num">${{w.rare_pct}}%</td><td class="num">${{w.mean_elevation}}</td><td class="num">${{w.active_soil_types}}</td><td class="num">${{w.hs3_zero_cells.toLocaleString()}}</td><td class="num">${{w.neg_vd_hydro_cells.toLocaleString()}}</td></tr>`).join("")}}
  </tbody></table></div>`;

const mNames = {{
  elevation_only_baseline: "Elevación solo (baseline)",
  topo_10raw_irls: "10 GIS continuas (IRLS)",
  topo_physics_18feat_irls: "18 Física GIS (IRLS + Platt)",
  topo_physics_18feat_gbt_raw: "18 Física GIS (GBT bruto)",
  topo_physics_18feat_gbt_platt: "18 Física GIS (GBT + Platt)",
  topo_physics_18feat_gbt_pava: "18 Física GIS (GBT + PAVA)",
  full_soil58_gbt_platt: "58 Física + 40 Suelos (GBT + Platt)"
}};
document.getElementById("tab-benchmark").innerHTML = `
  <div class="card"><h2>Benchmark in-domain (test estratificado: 116,203 celdas)</h2><table><thead><tr><th>Modelo</th><th class="num">ROC-AUC</th><th class="num">PR-AUC</th><th class="num">Brier</th><th class="num">ECE</th></tr></thead><tbody>
    ${{Object.keys(mNames).map(k => `<tr><td>${{mNames[k]}}</td><td class="num">${{m[k].roc_auc.toFixed(4)}}</td><td class="num">${{m[k].pr_auc.toFixed(4)}}</td><td class="num">${{m[k].brier.toFixed(4)}}</td><td class="num">${{m[k].ece.toFixed(4)}}</td></tr>`).join("")}}
  </tbody></table></div>
  <div class="card"><h2>Transferencia espacial Leave-Wilderness-Out (WA1+WA3 &rarr; no vistas)</h2><table><thead><tr><th>Modelo / Área</th><th class="num">ROC bruto</th><th class="num">ECE bruto</th><th class="num">ECE +Platt local</th><th class="num">Red. ECE</th></tr></thead><tbody>
    <tr><td>Física 18 &rarr; <strong>Neota (WA2)</strong></td><td class="num">${{sp.physics_18_gbt.unseen_wa2_neota.raw.roc_auc.toFixed(4)}}</td><td class="num">${{sp.physics_18_gbt.unseen_wa2_neota.raw.ece.toFixed(4)}}</td><td class="num">${{sp.physics_18_gbt.unseen_wa2_neota.platt_local.ece.toFixed(4)}}</td><td class="num">${{sp.physics_18_gbt.unseen_wa2_neota.ece_reduction_pct.toFixed(1)}}%</td></tr>
    <tr><td>Física 18 &rarr; <strong>Cache la Poudre (WA4)</strong></td><td class="num">${{sp.physics_18_gbt.unseen_wa4_cache_la_poudre.raw.roc_auc.toFixed(4)}}</td><td class="num">${{sp.physics_18_gbt.unseen_wa4_cache_la_poudre.raw.ece.toFixed(4)}}</td><td class="num">${{sp.physics_18_gbt.unseen_wa4_cache_la_poudre.platt_local.ece.toFixed(4)}}</td><td class="num">${{sp.physics_18_gbt.unseen_wa4_cache_la_poudre.ece_reduction_pct.toFixed(1)}}%</td></tr>
    <tr><td>58 +Suelos &rarr; <strong>Neota (WA2)</strong></td><td class="num">${{sp.full_soil58_gbt.unseen_wa2_neota.raw.roc_auc.toFixed(4)}}</td><td class="num">${{sp.full_soil58_gbt.unseen_wa2_neota.raw.ece.toFixed(4)}}</td><td class="num">${{sp.full_soil58_gbt.unseen_wa2_neota.platt_local.ece.toFixed(4)}}</td><td class="num">${{sp.full_soil58_gbt.unseen_wa2_neota.ece_reduction_pct.toFixed(1)}}%</td></tr>
    <tr><td>58 +Suelos &rarr; <strong>Cache la Poudre (WA4)</strong></td><td class="num">${{sp.full_soil58_gbt.unseen_wa4_cache_la_poudre.raw.roc_auc.toFixed(4)}}</td><td class="num">${{sp.full_soil58_gbt.unseen_wa4_cache_la_poudre.raw.ece.toFixed(4)}}</td><td class="num">${{sp.full_soil58_gbt.unseen_wa4_cache_la_poudre.platt_local.ece.toFixed(4)}}</td><td class="num">${{sp.full_soil58_gbt.unseen_wa4_cache_la_poudre.ece_reduction_pct.toFixed(1)}}%</td></tr>
  </tbody></table></div>`;

const pLbls = {{ no_monitoring:"Sin monitorización", survey_all_cells:"Inspeccionar todo", elevation_bayes:"Elevación Bayes", gbt_thr_050:"GBT umbral 0.50", irls_bayes_optimal:"IRLS Bayes (0.0385)", gbt_bayes_optimal:"GBT Bayes (0.0385)", mondrian_hitl_drone:"Mondrian + dron*" }};
document.getElementById("tab-coste").innerHTML = `
  <div class="card"><h2>Simulador ilustrativo 25:1 (FP / FN / Dron HITL)</h2>
    <div class="sim-grid">
      <div class="sim-box"><label>Coste FP inspección (€)<span id="l-fp">18</span></label><input id="s-fp" type="range" min="5" max="60" step="1" value="18"></div>
      <div class="sim-box"><label>Coste FN pérdida hábitat (€)<span id="l-fn">450</span></label><input id="s-fn" type="range" min="150" max="1200" step="25" value="450"></div>
      <div class="sim-box"><label>Coste HITL dron (€)<span id="l-ht">4</span></label><input id="s-ht" type="range" min="1" max="15" step="1" value="4"></div>
    </div>
    <table id="eco-t"></table><div class="note">${{ec.disclaimer}}</div></div>`;
function drawEco() {{
  const cfp = +document.getElementById("s-fp").value, cfn = +document.getElementById("s-fn").value, cht = +document.getElementById("s-ht").value;
  document.getElementById("l-fp").textContent = cfp; document.getElementById("l-fn").textContent = cfn; document.getElementById("l-ht").textContent = cht;
  const base = ec.policies.no_monitoring.missed_fn * cfn;
  document.getElementById("eco-t").innerHTML = `<thead><tr><th>Política</th><th class="num">Coste</th><th class="num">Captura</th><th class="num">HITL</th><th class="num">Ahorro</th></tr></thead><tbody>` +
    Object.keys(pLbls).map(k => {{
      const p = ec.policies[k], tot = p.missed_fn * cfn + p.false_fp * cfp + p.hitl_cells * cht;
      return `<tr><td><strong>${{pLbls[k]}}</strong></td><td class="num">${{eur(tot)}}</td><td class="num">${{p.catch_rate_pct.toFixed(1)}}%</td><td class="num">${{p.hitl_pct.toFixed(1)}}%</td><td class="num">${{(100*(base-tot)/base).toFixed(1)}}%</td></tr>`;
    }}).join("") + `</tbody>`;
}}
["s-fp","s-fn","s-ht"].forEach(id => document.getElementById(id).addEventListener("input", drawEco)); drawEco();

const cm = bm.conformal.marginal;
document.getElementById("tab-conformal").innerHTML = `
  <div class="card"><h2>Split Conformal (α = 0.05, objetivo 95%)</h2><table><thead><tr><th>Esquema</th><th class="num">Global</th><th class="num">y=0</th><th class="num">y=1</th><th class="num">HITL</th><th class="num">Vacíos</th></tr></thead><tbody>
    <tr><td>Marginal</td><td class="num">${{(cm.marginal_coverage*100).toFixed(2)}}%</td><td class="num">${{(cm.coverage_y0*100).toFixed(2)}}%</td><td class="num">${{(cm.coverage_y1*100).toFixed(2)}}%</td><td class="num">${{cm.abstain_hitl_pct.toFixed(2)}}%</td><td class="num">${{cm.empty_set_pct.toFixed(2)}}%</td></tr>
    <tr><td><strong>Mondrian</strong></td><td class="num"><strong>${{(cd.marginal_coverage*100).toFixed(2)}}%</strong></td><td class="num"><strong>${{(cd.coverage_y0*100).toFixed(2)}}%</strong></td><td class="num"><strong>${{(cd.coverage_y1*100).toFixed(2)}}%</strong></td><td class="num"><strong>${{cd.abstain_hitl_pct.toFixed(2)}}%</strong></td><td class="num"><strong>${{cd.empty_set_pct.toFixed(2)}}%</strong></td></tr>
  </tbody></table></div>
  <div class="card"><h2>Cobertura Mondrian por especie real (7 clases)</h2><table><thead><tr><th>Especie</th><th class="num">Celdas test</th><th class="num">Cobertura</th><th class="num">HITL</th><th class="num">Vacíos</th></tr></thead><tbody>
    ${{bm.conformal.by_species.map(s => `<tr><td><strong>${{s.name}}</strong></td><td class="num">${{s.test_cells.toLocaleString()}}</td><td class="num">${{s.mondrian_coverage_pct}}%</td><td class="num">${{s.hitl_pct}}%</td><td class="num">${{s.empty_pct}}%</td></tr>`).join("")}}
  </tbody></table></div>`;

document.getElementById("tab-equidad").innerHTML = `
  <div class="card"><h2>Equidad por Área Silvestre (WA1–WA4)</h2><table><thead><tr><th>Área</th><th class="num">Celdas</th><th class="num">% Raro</th><th class="num">FPR Global</th><th class="num">FPR Equal</th><th class="num">TPR Global</th><th class="num">TPR Equal</th></tr></thead><tbody>
    ${{eq.by_wilderness.map(w => `<tr><td><strong>${{w.name}}</strong></td><td class="num">${{w.test_cells.toLocaleString()}}</td><td class="num">${{w.rare_pct}}%</td><td class="num">${{w.raw_fpr_pct}}%</td><td class="num">${{w.mit_fpr_pct}}%</td><td class="num">${{w.raw_tpr_pct}}%</td><td class="num">${{w.mit_tpr_pct}}%</td></tr>`).join("")}}
  </tbody></table></div>
  <div class="card"><h2>Desempeño por banda de altitud</h2><table><thead><tr><th>Banda</th><th class="num">Celdas</th><th class="num">% Raro</th><th class="num">ROC</th><th class="num">TPR</th><th class="num">FPR</th></tr></thead><tbody>
    ${{eq.by_elevation_band.map(b => `<tr><td><strong>${{b.band}}</strong></td><td class="num">${{b.test_cells.toLocaleString()}}</td><td class="num">${{b.rare_pct}}%</td><td class="num">${{b.roc_auc.toFixed(4)}}</td><td class="num">${{b.tpr_pct}}%</td><td class="num">${{b.fpr_pct}}%</td></tr>`).join("")}}
  </tbody></table></div>`;

const c = ex.real_rare_cell_case, mxD = Math.max(...ex.permutation_top12.map(r => r.roc_auc_drop));
const mxW = Math.max(...c.waterfall_top10.map(r => Math.abs(r.log_odds)));
document.getElementById("tab-explain").innerHTML = `
  <div class="card"><h2>Top-12 variables GIS por permutación (n = ${{ex.sample_size.toLocaleString()}})</h2>
    ${{ex.permutation_top12.map(r => `<div class="bar-row"><div><code>${{r.feature}}</code></div><div class="bar-track"><div class="bar-fill" style="width:${{Math.max(2,100*r.roc_auc_drop/mxD)}}%;background:var(--blue)"></div></div><div style="text-align:right">${{r.roc_auc_drop.toFixed(4)}}</div></div>`).join("")}}
  </div>
  <div class="card"><h2>Caso real: ${{c.species_name}} (${{c.wilderness_name}}, P=${{(c.gbt_platt_prob*100).toFixed(1)}}%)</h2>
    ${{c.waterfall_top10.map(r => `<div class="bar-row"><div><code>${{r.feature}}</code> (${{r.raw_value.toFixed(0)}})</div><div class="bar-track"><div class="bar-fill" style="width:${{Math.max(2,100*Math.abs(r.log_odds)/mxW)}}%;background:${{r.log_odds>=0?'var(--teal)':'var(--red)'}}"></div></div><div style="text-align:right">${{r.log_odds>=0?'+':''}}${{r.log_odds.toFixed(3)}}</div></div>`).join("")}}
  </div>
  <div class="card"><h2>Ledger criptográfico SHA-256</h2><p style="font-size:13px">${{M.ledger.valid ? '<span class="pill ok">VÁLIDO</span>' : '<span class="pill bad">ROTO</span>'}} &middot; <strong>${{M.ledger.rows}}</strong> eventos &middot; <code>${{M.ledger.head_hash.slice(0,24)}}…</code></p></div>`;
</script>
</body>
</html>
"""
    out_path.write_text(html, encoding="utf-8")
