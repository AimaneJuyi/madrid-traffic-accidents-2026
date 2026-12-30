# Registro de hallazgos

Usar `templates/insight_template.md` para cada nuevo hallazgo. No borrar ni reemplazar registros previos sin anotación.

Nota: INS-001 to INS-004 (initial profiling, duplicates, content of the bicycle file, definition of is_cyclist) were recorded in session 1; add them from the session 1 transcript.

Annotation (2026-12-17): entries reformatted to the template; unverified fields and entries (INS-010, INS-012) were left out.

## INS-005 — Temporal concentration
- **Fecha:** 2026-11-04
- **Pregunta / hipótesis:** RQ-001 / HYP-001
- **Dataset, versión y unidad de análisis:** Accidentes de tráfico de Madrid (Policía Municipal), 01-01 a 31-08-2026; working CSV SHA-256 a8f1ed4a5c372303041a7c96f3d1cf01058ef5f458792742e893ddebcc36924b; accident report (`num_expediente`)
- **Procedimiento, filtros y variables:** `src/analyze_rq001_rq002.py`; within-group shares by hour, weekday, month; B = 860, C = 13,528
- **Evidencia numérica:** Hour: B 18:00 68/860 (7.91%), C 14:00 909/13,528 (6.72%). Weekday: B Thursday 135/860 (15.70%), C Friday 2,198/13,528 (16.25%). Month: B June 154/860 (17.91%), C May 1,891/13,528 (13.98%). Source: `reports/rq001_rq002_summary.json`
- **Visualización:** `reports/rq001_hour.html`, `rq001_weekday.html`, `rq001_month.html`
- **Resultado observado:** The peak hour, weekday and month differ between B and C.
- **Interpretación, sin confundir causalidad:** Descriptive difference in timing; it does not show why, or that any time is riskier.
- **Limitaciones / explicación alternativa:** "Daytime" and "warmer months" are not defined; coverage stops in August; no exposure data.
- **Estado:** No evaluable

## INS-006 — Districts
- **Fecha:** 2026-11-04
- **Pregunta / hipótesis:** RQ-002 / HYP-002
- **Dataset, versión y unidad de análisis:** Accidentes de tráfico de Madrid (Policía Municipal), 01-01 a 31-08-2026; working CSV SHA-256 a8f1ed4a5c372303041a7c96f3d1cf01058ef5f458792742e893ddebcc36924b; accident report
- **Procedimiento, filtros y variables:** `src/analyze_rq001_rq002.py`; district share = B/(B+C)
- **Evidencia numérica:** Carabanchel and Centro 81 bicycle reports each. Shares: Centro 81/771 (10.51%), Moncloa-Aravaca 68/765 (8.89%), Arganzuela 57/652 (8.74%). Source: `reports/rq002_district_counts_and_shares.csv`
- **Visualización:** `reports/rq002_district_accident_counts.html`, `rq002_district_bicycle_share.html`
- **Resultado observado:** Centro has the highest bicycle share; it ties with Carabanchel in count.
- **Interpretación, sin confundir causalidad:** Share of reported accidents, not risk of cycling in a district.
- **Limitaciones / explicación alternativa:** No central/peripheral classification is defined; no exposure data.
- **Estado:** No evaluable

## INS-007 — Injury severity and missingness
- **Fecha:** 2026-11-04
- **Pregunta / hipótesis:** RQ-003 / HYP-003
- **Dataset, versión y unidad de análisis:** Accidentes de tráfico de Madrid (Policía Municipal), 01-01 a 31-08-2026; working CSV SHA-256 a8f1ed4a5c372303041a7c96f3d1cf01058ef5f458792742e893ddebcc36924b; person row. A = 959 cyclists, B = 1,527 people in bicycle accidents, C = 31,795 people in other accidents (A is part of B)
- **Procedimiento, filtros y variables:** `src/analyze_rq003_*.py`; `lesividad`, `cod_lesividad`; shares among recorded severity; sensitivity excludes unknown `sexo` or `rango_edad`
- **Evidencia numérica:** "Sin asistencia sanitaria": A 15.96%, B 41.73%, C 63.62%. Care only at the scene: A 33.01%, B 23.43%, C 18.91%. Missing: A 138/959 (14.39%), B 281/1,527 (18.40%), C 14,397/31,795 (45.28%); in C: conductors 48.44%, passengers 36.56%, pedestrians 7.84%. Sensitivity: no assistance A 15.85%, C 63.48%; missing A 12.67%, C 38.33%
- **Visualización:** `reports/rq003_severity_a_vs_c.html`, `rq003_severity_b_vs_c.html`
- **Resultado observado:** Recorded severity distributions differ between groups; the sensitivity filter barely changes them.
- **Interpretación, sin confundir causalidad:** Descriptive contrast among records with severity; not a causal effect of cycling.
- **Limitaciones / explicación alternativa:** Differential missingness with unknown mechanism may bias shares; possible duplicate rows are kept.
- **Estado:** Validado (solo descriptivamente)

## INS-008 — Weather, accident type and cyclist profile
- **Fecha:** 2026-11-04
- **Pregunta / hipótesis:** RQ-004, RQ-005 / HYP-004, HYP-005
- **Dataset, versión y unidad de análisis:** Accidentes de tráfico de Madrid (Policía Municipal), 01-01 a 31-08-2026; working CSV SHA-256 a8f1ed4a5c372303041a7c96f3d1cf01058ef5f458792742e893ddebcc36924b; accident report (B 860, C 13,528) for weather and type; person row (A 959, C 31,795) for age and sex
- **Procedimiento, filtros y variables:** `src/analyze_rq004_rq005.py`; full group denominators, missing and "Desconocido" shown separately
- **Evidencia numérica:** Falls: B 315/860 (36.63%), C 915/13,528 (6.76%). C leading type: Colisión fronto-lateral 3,215 (23.77%). "Despejado": B 80.70%, C 70.22%. Weather missing: B 35 (4.07%), C 1,776 (13.13%). Men: A 731/959 (76.23%), C 18,877/31,795 (59.37%). Leading named age: A 25-29 142 (14.81%), C 45-49 (9.95%). Unknown age: A 2.09%, C 11.67%; unknown sex: A 2.09%, C 11.50%
- **Visualización:** `reports/rq004_accident_type.html`, `rq004_weather.html`, `rq005_age_range.html`, `rq005_sex.html`
- **Resultado observado:** Falls are a larger share in B; most cyclist records are men; clear weather leads in both.
- **Interpretación, sin confundir causalidad:** Composition of reported accidents; weather or sex are not shown to cause them.
- **Limitaciones / explicación alternativa:** Not exposure-adjusted; more missing values in C.
- **Estado:** Validado (HYP-004); No evaluable (HYP-005, compuesta)

## INS-009 — Spatial distribution
- **Fecha:** 2026-11-04
- **Pregunta / hipótesis:** No linked RQ or HYP
- **Dataset, versión y unidad de análisis:** Accidentes de tráfico de Madrid (Policía Municipal), 01-01 a 31-08-2026; working CSV SHA-256 a8f1ed4a5c372303041a7c96f3d1cf01058ef5f458792742e893ddebcc36924b; accident report with valid coordinates (B 860, C 13,521)
- **Procedimiento, filtros y variables:** `src/map_accident_locations.py`; UTM, 1 km grid; excludes 5 C reports with missing coordinates and 2 at (0,0)
- **Evidencia numérica:** Busiest cell: B 20 reports (2.3256%), C 216 (1.5975%). Source: `reports/accident_locations_summary.json`
- **Visualización:** `reports/accident_locations_bicycle_vs_other.html`, `accident_locations_1km_density_bicycle_vs_other.html`
- **Resultado observado:** The largest single-cell share is higher in B than in C.
- **Interpretación, sin confundir causalidad:** Location of reports, not risk.
- **Limitaciones / explicación alternativa:** One maximum cell per group does not measure overall concentration; UTM zone and datum undocumented. Annotation: the earlier claim about concentration in central Madrid was removed because the analysis report does not support it.
- **Estado:** Ejecutado

## INS-011 — Rider profile (copilot)
- **Dataset, versión y unidad de análisis:** Accidentes de Madrid, 01-01 a 31-08-2026; person row, A = 959 cyclist records
- **Procedimiento, filtros y variables:** rider profile by `rango_edad`, `sexo`, `tipo_persona`
- **Evidencia numérica:** Conductor 887/959 (92.49%); men 731/959 (76.23%); largest age band 25-29, 142/959 (14.81%). Source: `reports/copilot/copilot_rider_profile_summary.json`, as cited in `copilot_proposals_next.md`
- **Resultado observado:** most cyclist records are "Conductor" and men.
- **Limitaciones / explicación alternativa:** descriptive, not exposure-adjusted.
- **Estado:** Ejecutado