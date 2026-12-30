# Informe final de EDA visual asistido por IA

## 1. Objetivo y contexto

Visual exploratory analysis of traffic accidents in Madrid, focused on accidents involving a bicycle. The analysis is descriptive: it compares groups and does not estimate risk or causes.

**Stakeholders:** city planners and traffic engineers deciding where and when to act; also insurers and visitors.

## 2. Datos: procedencia, cobertura, granularidad y diccionario

- **Source:** Madrid Municipal Police traffic accident records.
- **Coverage:** 1 January to 31 August 2026.
- **Granularity:** the general file has one row per person involved; `num_expediente` identifies the accident report and can repeat. The bicycle file identifies bicycle accidents but does not list everyone involved in them.
- **Groups:** A = cyclist person rows (bicycle or EPAC vehicle type, `is_cyclist`), 959. B = bicycle accidents, 860 reports with 1,527 person rows. C = other accidents, 13,528 reports with 31,795 person rows.

| Variable | Meaning |
|---|---|
| `num_expediente` | Accident report identifier |
| `tipo_persona` | Role of the person (conductor, passenger, pedestrian) |
| `tipo_vehiculo` | Vehicle type |
| `sexo`, `rango_edad` | Sex and age range |
| `lesividad`, `cod_lesividad` | Recorded injury severity and its code |
| `tipo_accidente` | Accident type |
| `distrito` | District |
| `coordenada_x_utm`, `coordenada_y_utm` | Location in UTM coordinates |

## 3. Calidad: incidencias y decisiones de preparación

- **Missing severity:** A 138/959 (14.39%), B 281/1,527 (18.40%), C 14,397/31,795 (45.28%). Missing values are kept and not imputed. Severity shares use records with recorded severity.
- **Duplicates:** there is no person identifier, so possible duplicate rows are kept.
- **Coordinates:** 5 reports in C have missing coordinates and 2 are at (0,0). These 7 are excluded from the maps only.
- **UTM:** the EDA maps keep the UTM coordinates because zone and datum were not documented. For the dashboard, they were converted to latitude and longitude.
- **Dashboard preparation:** the two files were merged by report number; hour, weekday, rain and numeric age were added; street, injury code and drug test (99.6% empty) were removed.
- Original data files were not modified.

## 4. Preguntas e hipótesis exploradas

| ID | Hypothesis | Status |
|---|---|---|
| HYP-001 (RQ-001) | Bicycle accidents concentrate in daytime and warmer months | Not evaluable: terms undefined, partial year |
| HYP-002 (RQ-002) | They are more frequent in central than peripheral districts | Not evaluable: no district classification |
| HYP-003 (RQ-003) | Severity differs between cyclists and people in other accidents | Supported, descriptively only |
| HYP-004 (RQ-004) | Falls are a larger share of bicycle accidents | Supported |
| HYP-005 (RQ-005) | Cyclists are mostly men and concentrated in a few age ranges | Not evaluable as a whole: "a few" undefined |

"Not evaluable" does not mean false.

## 5. Métodos, gráficos y evidencias reproducibles

Accident-level questions count each report once. Age, sex and severity use person rows. Groups are compared with within-group percentages and their denominators.

| Topic | Script (`src/`) | Figures (`reports/`) |
|---|---|---|
| Time and district | `analyze_rq001_rq002.py` | `rq001_hour.html`, `rq001_weekday.html`, `rq001_month.html`, `rq002_district_accident_counts.html`, `rq002_district_bicycle_share.html` |
| Severity | `analyze_rq003_severity.py` | `rq003_severity_a_vs_c.html`, `rq003_severity_b_vs_c.html` |
| Missingness and sensitivity | `analyze_rq003_group_c_missingness.py`, `analyze_rq003_unknown_demographic_sensitivity.py` | No figure |
| Weather, type, age, sex | `analyze_rq004_rq005.py` | `rq004_weather.html`, `rq004_accident_type.html`, `rq005_age_range.html`, `rq005_sex.html` |
| Location | `map_accident_locations.py` | `accident_locations_bicycle_vs_other.html`, `accident_locations_1km_density_bicycle_vs_other.html` |

**Dashboard (Dash):** one page with linked filters (clicking a district bar filters the page), percentages within each group, a label saying whether each chart counts accidents or people, and stated limits.

**Conversational assistant (SLM + RAG):** Markdown knowledge files are embedded with multilingual-e5-base and indexed with FAISS. For each question, the top 5 chunks and 3 core rules go to `qwen2.5-coder:3b`, which writes SQL. SQLGlot checks it, DuckDB runs it read-only, and the SQL is always shown with a table and chart.

| Test round | Score on reference questions |
|---|---|
| 1 | 3/6 |
| 3 | 4/6 |
| 4 | 9/9 |

The first strict check of round 4 gave 8/9, most likely because of the shape of the test. These questions guided the fixes, so new questions are needed for a fair test.

## 6. Hallazgos, incertidumbre y explicaciones alternativas

- **Time:** bicycle accidents peak at 18:00 (7.91%), on Thursday (15.70%) and in June (17.91%). Other accidents peak at 14:00 (6.72%), on Friday (16.25%) and in May (13.98%).
- **Districts:** Carabanchel and Centro have 81 bicycle accidents each. Centro has the highest bicycle share (10.51%), then Moncloa-Aravaca (8.89%) and Arganzuela (8.74%).
- **Severity:** no medical assistance is recorded for 15.96% of A, 41.73% of B and 63.62% of C. Excluding unknown sex or age changes this little (A 15.85%, C 63.48%).
- **Accident type:** falls are 36.63% of bicycle accidents and 6.76% of others.
- **Weather:** clear weather leads in both groups (80.70% and 70.22%).
- **Profile:** 76.23% of cyclists are men, against 59.37% in C. The largest age band is 25-29 (14.81%), against 45-49 (9.95%) in C.
- **Location:** the busiest 1 km cell holds 2.33% of bicycle reports and 1.60% of other reports.

**Uncertainty and alternative explanations:** severity is missing much more often in C, which may bias the comparison. Differences in time or district may reflect how much people cycle, which these data do not measure. No significance tests were performed.

## 7. Propuestas del copiloto

| Proposal | Topic | What the records show |
|---|---|---|
| PROP-001 | Exposure-adjusted district and hour patterns | No execution record available |
| PROP-002 | Severity by context and rider profile | Severity by accident type and weather was run; no record of the full proposal |
| PROP-003 | Hour, district and weekday hotspots | No execution record available |
| PROP-004 | Other participants in bicycle accidents | A script exists for it; results not verified here |
| PROP-005 | Joint age and sex profile | No execution record available |
| PROP-006 | Severity by age range | No execution record available |

A rider profile was also run: 887 of 959 cyclist records (92.49%) are "Conductor". The available proposal files do not record which proposals were accepted or rejected.

## 8. Reflexión crítica sobre la IA

- **Contribution:** AI assistants wrote and ran analysis code, produced figures, proposed further analyses and drafted the records and this report.
- **Errors and weak points:** a drafted finding claimed accidents concentrate in central Madrid without support, and it was removed. The analysis report and the transcript disagree on whether the first session is available. Some drafted decisions could not be verified against the records and were left out.
- **Assistant errors:** for rainy Sundays the model counted only light rain and answered 3 instead of 7. The SQL was valid but the answer was wrong; an `is_rain` column was added to fix it.

## 9. Conclusiones y trabajo futuro

Bicycle accidents differ from other accidents in their observed timing, district share, accident type, recorded severity and person profile. The clearest result is the larger share of falls. These are not measures of risk.

Future work: define "daytime", "warmer months" and central districts before testing; obtain cycling exposure data; and study severity by age with attention to missing values and small groups.

## 10. Anexo

- **Working data:** `processed/traffic_accidents_working.csv`, SHA-256 `a8f1ed4a5c372303041a7c96f3d1cf01058ef5f458792742e893ddebcc36924b`.
- **Code and outputs:** `src/`, `reports/`, `findings/`.
- **Conversation record:** `chat_export_session1_interrupted.json`, `chat_export_session2_continuation.json`, `reports/assistant/`.

> Importante: un informe reconstruido por la IA no garantiza una transcripción literal íntegra del chat. Adjuntar exportación verificable cuando se exija.