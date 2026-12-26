# Arquitectura Medallion GIS (SQLite)

```text
UCI #31 covertype.zip (581,012 celdas 30m×30m)
   │
   ▼
[Bronze] bronze_gis_cells
   │  (10 continuas GIS + wilderness_id 1..4 + soil_type_id 1..40 + cover_type 1..7 + is_rare_ecosystem)
   ▼
[Silver] silver_gis_audit
   │  (auditoría por Área Silvestre: % raros, altitud media, suelos activos, hs_3pm=0, vd_hydro<0)
   ▼
[Gold] gold_split_summary
   • In-domain stratified (60/20/20): train / cal / test
   • Spatial Leave-Wilderness-Out: WA1+WA3 (source) -> WA2 Neota & WA4 Cache la Poudre (unseen)
```

## 8 aserciones SQL automatizadas
1. `bronze_gis_cells_581012`
2. `wilderness_onehot_mutex_100pct`
3. `soil_onehot_mutex_100pct`
4. `seven_cover_types_present`
5. `negative_vertical_hydrology_physics` (`>50,000`)
6. `hillshade_3pm_zero_shadow_flagged` (`>1,000`)
7. `rare_ecosystem_count_85871` (`Cottonwood/Willow = 2,747`)
8. `spatial_lwo_zero_wilderness_overlap` (`0` áreas compartidas)
