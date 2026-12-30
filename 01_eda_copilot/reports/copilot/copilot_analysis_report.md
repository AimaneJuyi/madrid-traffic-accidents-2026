# Copilot-Mode Analysis Report

## 1. Context

This session concerned a visual exploratory analysis of Madrid Municipal Police traffic accident records for 2026. The project documentation describes a partial-year dataset covering 1 January through 31 August 2026, with one row per person involved; multiple rows may share the same accident report identifier (`num_expediente`). The working dataset used for the approved analyses was `processed/traffic_accidents_working.csv`.

The copilot first proposed three possible explorations. These proposals were not analyses and were not run before student approval:

| Proposal | AI proposal | Student decision |
|---|---|---|
| PROP-001 | Exposure-adjusted district/hour patterns, using cycling or traffic volume as exposure where available. | **Rejected.** No cycling/traffic-volume exposure data were available, external sources were out of scope, and risk wording would be unsupported. Recorded in DEC-012. |
| PROP-002 | Severity by accident context and rider profile, including accident type, weather, and rider characteristics. | **Accepted.** The student specified A (cyclist person records) versus C (non-bicycle-accident person records), explicit denominators, separate severity missingness reporting, and merging/marking small cells. The rider-profile component was **accepted, initially not executed, then executed in a follow-up request** (DEC-016). |
| PROP-003 | Time-by-district/day interactions. | **Accepted with changes.** The student merged its useful temporal component with PROP-001, approved four time blocks and weekday/weekend comparisons, required counts and within-group shares, and prohibited risk claims. |

The accepted analyses were implemented and saved in [copilot_followup_analysis.py](../../src/copilot_followup_analysis.py). This report documents the saved outputs; it does not rerun or extend those analyses.

## 2. Analyses performed

### 2.1 Severity by accident type and weather

- **Unit:** Person record.
- **Groups:** A = `is_cyclist == True` (bicycle/EPAC person records); C = `is_bicycle_accident == False` (people in accidents not flagged as bicycle-involved).
- **Group denominators:** A = 959 person records; C = 31,795 person records.
- **Severity denominator:** Non-missing `lesividad` records for category-share tables. Severity missingness is calculated against each full group denominator.
- **Missing severity:**

| Group | Total person records | Missing severity | Missing share | Non-missing severity |
|---|---:|---:|---:|---:|
| A | 959 | 138 | 14.39% | 821 |
| C | 31,795 | 14,397 | 45.28% | 17,398 |

- **Technique:** For each context, the code grouped non-missing severity observations by context and severity, then plotted category shares in Plotly heatmaps. Context values with fewer than 10 non-missing-severity records within that group/context were merged to `Other/rare`; threshold = **10**. Missing context values were represented as `Missing` when retained as a sufficiently frequent category. Severity missingness itself was summarized separately rather than treated as a severity category.
- **Weather field:** The script selected the loaded dataset's ninth column by position (`df.columns[8]`) and renamed it `estado_meteorologico`. The saved summary key is also `estado_meteorologico`.
- **Visualization files:**
  - [copilot_severity_tipo_accidente.html](./copilot_severity_tipo_accidente.html)
  - [copilot_severity_estado_meteorologico.html](./copilot_severity_estado_meteorologico.html)

**Examples of the saved severity-by-accident-type results:** Among valid-severity A records in the `Caída` context, 82 (27.33%) were recorded as requiring medical attention at the scene, 73 (24.33%) as emergency treatment without admission, and 68 (22.67%) as admission of 24 hours or less. The corresponding C counts/shares were 343 (28.75%), 137 (11.48%), and 201 (16.85%). These shares use the valid-severity records within that context as denominators. They are descriptive distributions, not estimates of risk.

**Examples of the saved weather-context results:** In `Despejado` records, A had 105 (15.35%) with no medical assistance and 223 (32.60%) with assistance at the scene; C had 8,288 (61.80%) and 2,637 (19.66%), respectively. Percentages use valid-severity records in the relevant group and weather category. Weather missingness and the substantial difference in severity missingness between A and C limit direct interpretation; for example, the C `Missing` weather context contains 789 records (99.75% of valid-severity records in that context) categorized as no medical assistance.

### 2.2 Time blocks by weekday/weekend

- **Unit:** Distinct accident report (`num_expediente`), not person record.
- **Groups:** B = distinct reports flagged as bicycle-involved; C = distinct reports not flagged as bicycle-involved.
- **Denominators:** B = 860 distinct reports; C = 13,528 distinct reports.
- **Time blocks:** Night 00:00–05:59; Morning 06:00–11:59; Afternoon 12:00–17:59; Evening 18:00–23:59.
- **Day type:** Saturday and Sunday are `Weekend`; Monday through Friday are `Weekday`, mapped from the working dataset's existing `weekday` field.
- **Technique and visualization:** Counts and shares of each block/day-type combination were calculated within each group's full distinct-report denominator and displayed in grouped Plotly bars. The chart hover text shows counts; the y-axis shows within-group shares.
- **Files:**
  - [copilot_time_blocks_weekday_weekend.html](./copilot_time_blocks_weekday_weekend.html)
  - [copilot_time_blocks_weekday_weekend.csv](./copilot_time_blocks_weekday_weekend.csv)

Aggregating the four saved weekend time-block counts gives **B: 258/860 reports (30.0%)** and **C: 3,153/13,528 reports (23.3%)**. These are each group's overall share of accident reports occurring on weekends, not per-day rates; no adjustment by the number of weekend days or exposure is made.

| Group | Day type | Time block | Reports | Share within group |
|---|---|---|---:|---:|
| B | Weekday | Night | 34 | 3.95% |
| B | Weekend | Night | 41 | 4.77% |
| B | Weekday | Morning | 110 | 12.79% |
| B | Weekend | Morning | 62 | 7.21% |
| B | Weekday | Afternoon | 216 | 25.12% |
| B | Weekend | Afternoon | 77 | 8.95% |
| B | Weekday | Evening | 242 | 28.14% |
| B | Weekend | Evening | 78 | 9.07% |
| C | Weekday | Night | 607 | 4.49% |
| C | Weekend | Night | 542 | 4.01% |
| C | Weekday | Morning | 2,793 | 20.65% |
| C | Weekend | Morning | 618 | 4.57% |
| C | Weekday | Afternoon | 3,931 | 29.06% |
| C | Weekend | Afternoon | 1,027 | 7.59% |
| C | Weekday | Evening | 3,044 | 22.50% |
| C | Weekend | Evening | 966 | 7.14% |

### 2.3 Rider profile: age, sex, and person role (DEC-016)

The previously accepted rider-profile component was subsequently executed using [copilot_rider_profile_analysis.py](../../src/copilot_rider_profile_analysis.py). It compares person-record group A (`is_cyclist == True`) with C (`is_bicycle_accident == False`) using denominators **959** and **31,795**, respectively. Shares use the full group denominator. `Desconocido` and missing values are kept separate; categories under 10 records are merged into `Other/rare` within each group-variable.

| Variable | Group A examples | Group C examples |
|---|---|---|
| Age range | 25–29: 142 (14.81%); 30–34: 126 (13.14%); 21–24: 121 (12.62%); `Desconocido`: 20 (2.09%); `Other/rare`: 18 (1.88%) | `Desconocido`: 3,711 (11.67%); 45–49: 3,162 (9.94%); 30–34: 3,056 (9.61%); no age category under 10 |
| Sex | `Hombre`: 731 (76.23%); `Mujer`: 208 (21.69%); `Desconocido`: 20 (2.09%) | `Hombre`: 18,877 (59.37%); `Mujer`: 9,262 (29.13%); `Desconocido`: 3,656 (11.50%) |
| Person role (`tipo_persona`) | `Conductor`: 887 (92.49%); `Peatón`: 68 (7.09%); `Other/rare`: 4 (0.42%), combining `Pasajero` (4) | `Conductor`: 25,686 (80.79%); `Pasajero`: 5,140 (16.17%); `Peatón`: 969 (3.05%) |

There were no blank/missing age, sex, or person-role values in either group. For A, `Other/rare` age combines `De 6 a 9 años` (3), `De 70 a 74 años` (9), and `Menor de 5 años` (6). The charts were subsequently refined under DEC-017: legends show “Cyclists (A), n=959” and “Other accidents (C), n=31,795”; the footnote is wrapped and fully visible; age-chart `Desconocido` and `Other/rare` appear last with `Desconocido` in grey, and the age footnote explains the A merge.

Outputs: [age chart](./copilot_rider_profile_rango_edad.html), [sex chart](./copilot_rider_profile_sexo.html), [person-role chart](./copilot_rider_profile_tipo_persona.html), [summary CSV](./copilot_rider_profile_summary.csv), and [summary JSON](./copilot_rider_profile_summary.json).

### 2.4 Second round of proposals and PROP-004 execution (DEC-018)

After reviewing prior results including the rider profile, the AI proposed:

| Proposal | Proposal scope | Student decision and reason |
|---|---|---|
| PROP-004 | Compare cyclists A with B−A (participants in bicycle-involved accidents not flagged as cyclists) for person role, age, sex, and recorded severity. | **Accepted and executed.** The student required person-level counts, within-group shares and denominators, separate severity missingness, merging categories under 10, and no risk claims. |
| PROP-005 | Examine the joint age-by-sex profile for A versus C. | **Rejected.** With 959 cyclist records, most age-by-sex cells were expected to have fewer than 10 records and add little beyond the separate age and sex charts. |
| PROP-006 | Describe recorded severity across age ranges for A versus C. | **Rejected.** Severity is missing for 14.39% of A and 45.28% of C; age-by-severity cells were expected to be too small and unreliable. |

PROP-004 is implemented in [copilot_prop004_participant_comparison.py](../../src/copilot_prop004_participant_comparison.py). The unit is a person record; denominators are **A = 959** and **B−A = 568**. A is cyclist-flagged people; B−A is people in bicycle-involved reports not flagged as cyclists. This label does not establish that each B−A record is definitively a non-cyclist.

Severity is missing in **A: 138/959 (14.39%)**, leaving 821 records with severity; and **B−A: 143/568 (25.18%)**, leaving 425 with severity. Role, age, and sex shares use full group denominators; severity shares use the recorded-severity denominator.

| Variable | A examples | B−A examples |
|---|---|---|
| `tipo_persona` | `Conductor`: 887 (92.49%); `Peatón`: 68 (7.09%); `Other/rare`: 4 (0.42%), from `Pasajero` (4) | `Conductor`: 496 (87.32%); `Pasajero`: 69 (12.15%); `Other/rare`: 3 (0.53%), from `Peatón` (3) |
| Age range | 25–29: 142 (14.81%); `Desconocido`: 20 (2.09%); `Other/rare`: 18 (1.88%) | 40–44: 66 (11.62%); `Desconocido`: 58 (10.21%); `Other/rare`: 11 (1.94%) |
| Sex | `Hombre`: 731 (76.23%); `Mujer`: 208 (21.69%); `Desconocido`: 20 (2.09%) | `Hombre`: 366 (64.44%); `Mujer`: 146 (25.70%); `Desconocido`: 56 (9.86%) |
| Recorded severity | Assistance at scene: 271/821 (33.01%); no assistance: 131/821 (15.96%); admission ≤24h: 132/821 (16.08%) | No assistance: 389/425 (91.53%); assistance at scene: 21/425 (4.94%); `Other/rare`: 15/425 (3.53%) |

For severity, B−A's `Other/rare` combines five categories with counts 5, 4, 3, 2, and 1 (all under 10). The four PROP-004 charts received a presentation-only layout fix under DEC-019: increased bottom margin and lower footnote placement; the severity footnote says categories are not ordered by severity and explains the B−A rare-category merge. The PROP-004 outputs are the [role](./copilot_prop004_tipo_persona.html), [age](./copilot_prop004_rango_edad.html), [sex](./copilot_prop004_sexo.html), and [severity](./copilot_prop004_lesividad.html) charts, plus [summary CSV](./copilot_prop004_participant_comparison.csv) and [summary JSON](./copilot_prop004_participant_comparison.json).

### 2.5 Python implementation and bug correction

The saved script reads the working CSV with semicolon separation, UTF-8-with-BOM encoding, decimal commas, and `num_expediente` as a string. It uses pandas and NumPy for preparation and summaries, and Plotly for HTML visualizations. The relevant corrected time logic in the saved script is:

```python
report_level = df.drop_duplicates("num_expediente").copy()
report_level["time_block"] = pd.to_datetime(
    report_level["hora"], format="%H:%M:%S", errors="coerce"
).dt.hour.apply(make_time_block)
report_level["day_type"] = report_level["weekday"].map(
    lambda value: "Weekend" if str(value).strip() in {"Saturday", "Sunday"} else "Weekday"
)
```

The initial version incorrectly parsed ISO dates (`YYYY-MM-DD`) using `%d/%m/%Y`. The retained debugging response reported that this produced 33,322 invalid parsed dates and an erroneous day-type count of 33,322 `Weekday` records. The reported weekday row counts were Friday 5,362; Thursday 5,095; Wednesday 5,037; Tuesday 4,929; Monday 4,632; Saturday 4,263; Sunday 4,004. The correction uses the existing `weekday` column and the final time analysis deduplicates to report level before counting. The bug and fix are recorded in DEC-015 of [decisions.md](../../findings/decisions.md).

The source CSVs were not modified. The approved analyses used the working dataset and wrote code and outputs to `src/` and `reports/copilot/`.

## 3. Findings with supporting evidence

1. **Severity missingness differs between A and C.** The saved summary JSON reports 138/959 (14.39%) missing severity records in A and 14,397/31,795 (45.28%) in C. Severity comparisons are therefore based on observed severity and may be affected by differential missingness.
2. **Observed severity distributions vary by accident context.** In the `Caída` context, the saved JSON reports 68/300 (22.67%) A records and 201/1,193 (16.85%) C records with admission of 24 hours or less; it reports 73/300 (24.33%) A records and 137/1,193 (11.48%) C records with emergency treatment without admission. These are within-context shares among valid severity records. They do not establish causal effects or relative risk.
3. **Weather-context records include missing categories and uneven recording.** In the clear-weather category, the saved JSON reports 105/684 A records (15.35%) and 8,288/13,411 C records (61.80%) with no medical assistance. In the C group, the retained `Missing` weather context includes 789 records with no medical assistance (99.75% of valid-severity records in that context). This pattern should be interpreted with the missingness and group-composition caveats, not as evidence that weather caused a severity outcome.
4. **The corrected report-level time chart contains weekend reports.** For B, the largest listed cell is Weekday/Evening with 242 reports (28.14% of 860), followed by Weekday/Afternoon with 216 (25.12%). For C, the largest cells are Weekday/Afternoon with 3,931 (29.06% of 13,528), Weekday/Evening with 3,044 (22.50%), and Weekday/Morning with 2,793 (20.65%). Weekend values are non-zero in both groups; for example B has 78 Weekend/Evening reports (9.07%) and C has 966 (7.14%).
5. **The rider-profile proposal was eventually completed.** The age, sex, and person-role portion of proposal 2 was accepted, initially not executed, then executed in a follow-up request (DEC-016). In A vs C, A was 76.23% men and C was 59.37%; `Desconocido` age was 2.09% in A and 11.67% in C. The A age band with the largest share was 25–29 (142/959; 14.81%).
6. **Cyclist records and other participants in bicycle-involved accidents have different observed profiles.** In PROP-004, A (n=959) was compared with B−A (n=568). `Conductor` represented 92.49% of A and 87.32% of B−A; `Pasajero` represented 12.15% of B−A (69 records). The B−A severity-missing share was 25.18%, versus 14.39% in A; among records with severity reported, “Sin asistencia sanitaria” was 389/425 (91.53%) in B−A and 131/821 (15.96%) in A. This is a descriptive contrast and is especially limited by differential severity missingness.
7. **The share of reports occurring on weekends was higher in B than C in the saved time-block output.** Summing the four weekend time-block counts gives B 258/860 (30.0%) and C 3,153/13,528 (23.3%). These are overall weekend shares, not per-day rates; the output does not adjust for the number of weekend days or exposure.

Supporting artifacts are [copilot_followup_summary.json](./copilot_followup_summary.json), [copilot_time_blocks_weekday_weekend.csv](./copilot_time_blocks_weekday_weekend.csv), the three HTML visualizations above, and [copilot_followup_analysis.py](../../src/copilot_followup_analysis.py).

## 4. Conclusions and limitations

The approved outputs provide descriptive person-level comparisons of severity and participant profiles, plus report-level comparisons of time patterns. Correcting the date parsing and using the existing weekday field resolved the all-weekday classification; deduplicating by accident report aligned the time unit with accident-level time variables. The later rider-profile work (DEC-016) and A-vs-B−A comparison (PROP-004, DEC-018) were completed after the initial proposal round. All results remain descriptive and should not be described as risk rates or causal effects.

Key limitations:

- The data cover only recorded Municipal Police accidents and a partial 2026 period (January–August); unreported events and other sources are outside the dataset.
- No cycling- or traffic-volume exposure denominator is available, so counts and within-group shares do not measure accident risk.
- Severity is missing for 14.39% of A and 45.28% of C records; the missingness mechanism is not established.
- Small context categories were merged at the specified threshold of fewer than 10 records, reducing category detail.
- Weather values include missing/unknown categories, and the weather field was identified positionally in the script before being renamed.
- Group A is the cyclist person-record group, while B and C in the time chart are distinct accident-report groups. These groups and units are not interchangeable.
- A and B−A describe person records in bicycle-involved accidents; B−A means records not flagged as cyclists, not verified non-cyclists. A/C person profiles and B/C report-level time comparisons use different units and denominators.
- Rider-profile and PROP-004 small categories were merged at the threshold of fewer than 10 records, so those charts do not preserve detail for every rare category.
- Severity missingness is substantial and differs by group: 14.39% in A, 25.18% in B−A, and 45.28% in C. Observed-severity comparisons may be affected; the missingness mechanism is unknown.
- Weekend shares aggregate reports across the four weekend time blocks and are not per-day rates.
- Exact duplicate person rows remain unresolved in the working dataset; this can affect person-record profile counts.
- The report is descriptive; no statistical significance testing, causal inference, or risk modeling was performed.

DEC-016 records the rider-profile execution; DEC-017 records its chart presentation changes; DEC-018 records the second proposal-round accept/reject decisions; and DEC-019 records the PROP-004 layout fix. No new analysis was run while updating this report. Numerical statements were checked against saved summaries/CSVs and retained chat evidence; presentation changes did not alter analysis data.
