# Assistant-mode EDA analysis report

**Date:** 4 November 2026  
**Project:** Visual exploratory analysis of traffic accidents in Madrid, focusing on bicycle-involved accidents

## 1. Context

The analysis uses Municipal Police traffic accident records for Madrid from 1 January through 31 August 2026. The general dataset contains one row per person involved, so a report identifier (`num_expediente`) may occur on multiple rows. The bicycle file identifies reports involving a bicycle but does not contain every person involved in each such accident.

The project distinguishes:

- **A — Cyclist records:** person rows with bicycle or EPAC vehicle type (`is_cyclist`).
- **B — Bicycle-involved accidents:** reports whose ID appears in the bicycle file; at person level, all general-file participants in those reports are flagged.
- **C — Other accidents:** reports/person rows not flagged as bicycle-involved.

The previous chat was interrupted by a connection error at approximately 15:31 while RQ-001 and RQ-002 were underway. In the continuation chat, the existing RQ-001/RQ-002 script and outputs were verified rather than redone. The earlier interrupted chat itself was not available; this report covers evidence visible in the continuation and the files inspected there.

## 2. Analyses performed

### Verification of existing RQ-001/RQ-002 outputs

`src/analyze_rq001_rq002.py` was run in a temporary copy with the processed working CSV. Its regenerated JSON matched `reports/rq001_rq002_summary.json`, and the district CSV matched the saved report table row-for-row. The five RQ-specific Plotly charts were verified as non-empty HTML. No existing report or original source CSV was overwritten during that verification.

**Unit and denominators:** one distinct accident report. B = 860; C = 13,528; total = 14,388. Within-group percentages were used for the temporal distributions. For RQ-002 the district bicycle share is B/(B+C) within that district.

**Charts:** grouped percentage bars for hour, weekday, and month (`rq001_hour.html`, `rq001_weekday.html`, `rq001_month.html`); grouped horizontal district counts and a separate horizontal within-district share chart (`rq002_district_accident_counts.html`, `rq002_district_bicycle_share.html`).

### RQ-003 severity and missingness

`src/analyze_rq003_severity.py` reads `processed/traffic_accidents_working.csv`, checks that missingness in `lesividad` and `cod_lesividad` agrees, calculates group counts and observed-case severity shares, and creates two Plotly grouped horizontal bar charts.

| Group | Person rows | Severity missing | Severity recorded |
|---|---:|---:|---:|
| A | 959 | 138 (14.39%) | 821 |
| B | 1,527 | 281 (18.40%) | 1,246 |
| C | 31,795 | 14,397 (45.28%) | 17,398 |

The saved figures compare A vs C and B vs C. The chart percentages use records with severity recorded as their denominator; counts and denominators are included in hover details. Categories are alphabetically sorted to avoid implying an unverified ordinal severity scale.

`src/analyze_rq003_group_c_missingness.py` calculates group C severity missingness within each `tipo_persona`, `tipo_vehiculo`, `sexo`, and `rango_edad` category. It reproduces 48.44% missing for conductors, 36.56% for passengers, and 7.84% for pedestrians; 98.17% for `sexo = Desconocido`; and 97.87% for `rango_edad = Desconocido`. For vehicle types, missingness ranged from 0% in some categories with one or two observations to 100% in two very small categories; common categories included Turismo (48.68%), Furgoneta (51.07%), and Camión rígido (59.57%). These are unadjusted descriptive percentages; overlapping category relationships and small counts constrain interpretation.

`src/analyze_rq003_unknown_demographic_sensitivity.py` repeats the A-vs-C severity comparison after excluding a record if either sex or age range is `Desconocido`. It reproduces filtered denominators of 939 A records (820 with severity recorded) and 28,083 C records (17,318 with severity recorded). The largest category shares are essentially unchanged: no medical assistance is 15.85% in filtered A versus original 15.96%, and 63.48% in filtered C versus original 63.62%. Severity remains missing in 12.67% of filtered A and 38.33% of filtered C. The script does not impute values or write to the dataset.

### RQ-004 weather and accident type

`src/analyze_rq004_rq005.py` checks accident-level fields for consistency within report ID and uses one row per distinct `num_expediente` for RQ-004.

| Group | Accident reports |
|---|---:|
| B | 860 |
| C | 13,528 |

Weather and accident-type shares use all reports in each group as denominator, with missing categories retained separately. The grouped horizontal percentage charts are `rq004_weather.html` and `rq004_accident_type.html`.

- `Despejado` was the leading weather category: B 694/860 (80.70%); C 9,499/13,528 (70.22%).
- Weather was missing in B 35 (4.07%) and C 1,776 (13.13%). The explicit `Se desconoce` category occurred in B 2 (0.23%) and C 116 (0.86%).
- `Caída` was the leading type in B: 315/860 (36.63%). C’s leading type was `Colisión fronto-lateral`: 3,215/13,528 (23.77%). `Caída` accounted for 915/13,528 (6.76%) in C.
- Accident type was missing in B 0 and C 2 (0.01%); no explicit unknown category was recorded.

### RQ-005 age range and sex

RQ-005 uses person records and compares cyclist records A with other-accident records C. Group denominators are 959 and 31,795, respectively. Within-group percentages include all rows, with `Desconocido` shown separately. Grouped horizontal percentage charts are `rq005_age_range.html` and `rq005_sex.html`; age groups are ordered by age and sex categories are nominal.

- A’s most frequent named age range was 25–29: 142/959 (14.81%). C’s most frequent named range was 45–49: 3,162/31,795 (9.95%).
- `Desconocido` age range: A 20/959 (2.09%); C 3,711/31,795 (11.67%). There were no blank age ranges in either group.
- Men were the largest sex category: A 731/959 (76.23%); C 18,877/31,795 (59.37%).
- `Desconocido` sex: A 20/959 (2.09%); C 3,656/31,795 (11.50%). There were no blank sex values in either group.

### Accident-location maps

`src/map_accident_locations.py` makes one record per distinct accident report after checking that group and coordinates are consistent within each report. It creates:

1. `reports/accident_locations_bicycle_vs_other.html`: side-by-side Plotly ScatterGL point maps with common UTM extents and equal axis scales.
2. `reports/accident_locations_1km_density_bicycle_vs_other.html`: side-by-side 1 km × 1 km grid density panels. A cell value is the share of that group’s mappable reports in the cell; both panels have the same color scale (0–2.3256%).

There are 8 person rows with missing coordinates, corresponding to 5 C reports, and 5 person rows at `(0,0)`, corresponding to 2 C reports. Those 7 C reports were excluded from both maps. No B reports were excluded. Point-map denominators are B 860 and C 13,521; the same denominators are used for each density panel. All reports were assigned to grid cells: B’s maximum cell contains 20 reports (2.3256%); C’s maximum contains 216 (1.5975%).

The point-map caption was given additional bottom margin and explicit line breaks so the missing-coordinate note is visible. The density-map caption also includes the excluded report and person-row counts. Coordinates were not converted and no external basemap was used.

### Code and artifacts

Python scripts executed during the continuation:

- `src/analyze_rq001_rq002.py` — run in a temporary copy to verify the saved RQ-001/RQ-002 results.
- `src/analyze_rq003_severity.py` — compiled and run; output reconciliation and Plotly HTML checks passed.
- `src/analyze_rq003_group_c_missingness.py` — compiled and run; category denominators and missing-severity counts checked against the previously reported group C results.
- `src/analyze_rq003_unknown_demographic_sensitivity.py` — compiled and run; original and filtered A/C denominators, missingness, and category shares reproduced.
- `src/analyze_rq004_rq005.py` — compiled and run; group and category counts reconciled and four Plotly files were checked.
- `src/map_accident_locations.py` — compiled and run; coordinate counts, grid denominators, shared scale, captions, and HTML outputs were checked.

Machine-readable summaries and category CSVs are in `reports/`, alongside the figures. The analyzed working dataset SHA-256 recorded in summaries is `a8f1ed4a5c372303041a7c96f3d1cf01058ef5f458792742e893ddebcc36924b`.

## 3. Findings with supporting evidence

### RQ-001 — Temporal concentration

At accident-report level, B’s largest hour share is 18:00 (68/860; 7.91%) and C’s is 14:00 (909/13,528; 6.72%). B’s largest weekday share is Thursday (135/860; 15.70%); C’s is Friday (2,198/13,528; 16.25%). B’s leading month is June (154/860; 17.91%) and C’s is May (1,891/13,528; 13.98%). The recorded hypothesis that bicycle accidents concentrate in daytime and warmer months is **not evaluable as written** because “daytime” and “warmer months” have no operational definitions and coverage stops in August. Evidence: `INS-005`; `reports/rq001_rq002_summary.json`.

### RQ-002 — District counts and shares

Carabanchel and Centro tie for the largest bicycle-accident report count (81 each). Centro has the highest within-district bicycle share (81/771; 10.51%), followed by Moncloa-Aravaca (68/765; 8.89%) and Arganzuela (57/652; 8.74%). The central-versus-peripheral hypothesis is **not evaluable as written**, because no central/peripheral classification is defined. Evidence: `INS-006`; `reports/rq002_district_counts_and_shares.csv`.

### RQ-003 — Severity profile

Among records with severity recorded, `Sin asistencia sanitaria` accounts for 15.96% of A, 41.73% of B, and 63.62% of C. `Asistencia sanitaria sólo en el lugar del accidente` accounts for 33.01%, 23.43%, and 18.91%, respectively. The distribution-difference hypothesis is **supported descriptively**. Severity missingness is markedly higher in C (45.28%) than A (14.39%) or B (18.40%); observed-case shares may therefore be biased. Excluding records with unknown sex or age barely changes the category shares, but missing severity remains differential. Evidence: `INS-007`; `reports/rq003_severity_summary.json`; sensitivity figures recorded in the chat.

### RQ-004 — Weather and accident type

`Caída` is a substantially larger share of B than C reports (36.63% vs. 6.76%), so the stated fall-share hypothesis is **supported** by the observed records. `Despejado` is the most common weather category in both groups (80.70% of B; 70.22% of C), with more missing weather reports in C. These patterns are descriptive and not exposure-adjusted. Evidence: `INS-008`; `reports/rq004_rq005_summary.json`.

### RQ-005 — Cyclist demographic profile

Group A is 76.23% male. The most frequent named age band is 25–29 (14.81%); C includes 11.67% `Desconocido` age range and 11.50% `Desconocido` sex. The compound hypothesis “mostly men and concentrated in a few age ranges” is **not evaluable as a whole**: the male-majority part is observed, but “a few age ranges” has no predefined threshold. Evidence: `INS-008`; `reports/rq004_rq005_summary.json`.

### Spatial distribution

The point map plots all 860 B reports and 13,521 C reports with valid coordinates. The normalized density map uses the same fixed 1 km grid and shared color scale for both groups. These show report locations and relative within-group concentration per cell, not exposure-adjusted risk. Evidence: `INS-009`; `reports/accident_locations_summary.json`.

### Recorded RQ hypothesis statuses

The current statuses in `findings/hypotheses.md` are:

| RQ | Status | Basis |
|---|---|---|
| RQ-001 | Not evaluable | Undefined “daytime” / “warmer months” criteria; partial year |
| RQ-002 | Not evaluable | No defined central/peripheral district groups |
| RQ-003 | Supported, descriptively | Different observed severity shares; substantial differential missingness |
| RQ-004 | Supported | Falls 36.63% in B vs. 6.76% in C |
| RQ-005 | Not evaluable as a compound hypothesis | Male majority observed; no threshold for “few” age ranges |

## 4. Conclusions and limitations

1. Bicycle-involved reports have a distinct observed temporal, district, accident-type, severity, and person-profile composition in the comparisons performed. RQ-004’s fall share is the clearest direct match to its stated hypothesis.
2. Severity comparisons are conditional on having a recorded severity. The particularly high missing share in C may bias observed distributions; neither the missingness mechanism nor bias direction can be established from the available data. The unknown-age/sex exclusion sensitivity check changes the severity shares very little, but does not fix missing severity.
3. RQ-001, RQ-002, and the full compound RQ-005 hypotheses cannot be assessed as originally phrased without operational definitions. “Not evaluable” is not evidence that the hypothesis is false.
4. All results are based on police-registered records in a partial January–August 2026 period. They do not represent unregistered accidents or all exposure to traffic/cycling.
5. Person-row duplicate groups have not been deduplicated because the source lacks a person identifier and duplicate status is unresolved. Analyses that use person records retain those rows. Accident-level analyses count each `num_expediente` once.
6. Counts, category shares, and mapped densities are descriptive. No traffic volume, cycling exposure, or population denominator was available; they are not accident-risk rates. No causal inference or significance tests were performed.
7. The UTM zone and datum are undocumented in project context. Coordinates were kept in their supplied UTM values without conversion or an external basemap. Point overlap and grid aggregation can hide local spatial detail.
8. Original data files were not modified in the work documented here. Derived analysis outputs, scripts, figures, and findings were saved separately.
