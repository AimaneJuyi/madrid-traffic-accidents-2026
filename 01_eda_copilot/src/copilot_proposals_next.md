# Copilot-Mode: Next Exploration Proposals

These are proposals only. No data were reprocessed, no calculations were run, and no plots were generated for them. Each requires explicit student approval before execution.

## Evidence reviewed

The existing verified outputs show:

- The bicycle file contains 959 cyclist/bicycle-vehicle person records across 860 accident reports. The general file has 1,527 person records in those same bicycle-involved reports, including 568 records not flagged as bicycle/EPAC vehicle records (`findings/insights.md`, INS-003).
- The new A-vs-C rider profile compares age range, sex, and `tipo_persona` as separate distributions. Group denominators are A=959 and C=31,795 person records. For example, the largest A age category is 25–29 (142; 14.81%), A includes 731 men (76.23%), and 887 A records are `Conductor` (92.49%). The C unknown shares are higher for age and sex (`reports/copilot/copilot_rider_profile_summary.json`).
- Recorded severity distributions have already been compared by context and by A/C groups. Severity is missing in 138/959 A records (14.39%) and 14,397/31,795 C records (45.28%) (`reports/copilot/copilot_followup_summary.json` and `reports/rq003_severity_summary.json`).
- The time-block analysis is report-level and already compares B vs C; the rider-profile distributions are person-level A vs C. Exposure data are unavailable and external data are out of scope (DEC-012, DEC-014).

## PROP-004 — Profile the other participants in bicycle-involved accidents

**Priority: High** — This addresses a documented scope distinction in the source files and uses available records without external data.

- **Question / tentative expectation:** How do the person roles, age ranges, sex, and recorded severity of cyclist records compare with other person records in bicycle-involved accidents? The composition of other participants may differ from the cyclist-only profile.
- **Motivation / previous evidence:** INS-003 reports 1,527 general-file person records in bicycle-involved accidents: 959 bicycle/EPAC records and 568 records with another or missing vehicle type. The bicycle file alone does not enumerate every participant in each such accident.
- **Groups and unit:** Person records. A = `is_cyclist == True` (959 records); B\A = person records in bicycle-involved reports that are not flagged as cyclists (568 records, based on INS-003). Label B\A carefully as “not cyclist-flagged participants,” not as a guaranteed complete set of non-cyclists.
- **Variables / denominators:** `tipo_persona`, `rango_edad`, `sexo`, and optionally `lesividad`. Use the full subgroup denominator for role and demographic shares; for severity shares use only non-missing severity within each subgroup and report the full-denominator missing count/share separately.
- **Method / visualization:** Grouped horizontal bars for role, age, and sex with counts and within-group shares; an additional ordered severity comparison if approved. Keep `Desconocido` and missing separate. Merge/mark sparse categories using a predeclared threshold (suggested: fewer than 10 records).
- **What it could reveal:** Whether other people recorded in bicycle-involved accidents have a different role or demographic composition from bicycle/EPAC records.
- **Limitations:** A and B\A are person-record groups within bicycle-involved reports, not independent accident samples. Vehicle-type missingness means B\A is not proof that every row represents a non-cyclist. Duplicate source rows remain unresolved (INS-002). Severity missingness can bias observed-case comparisons. No risk or causal claim is supported.

## PROP-005 — Examine the joint age-by-sex profile

**Priority: Medium** — The separate age and sex marginals are already available; the joint view could reveal composition concealed by one-variable-at-a-time charts.

- **Question / tentative expectation:** Does the joint age-range and sex composition of cyclist records differ descriptively from that of person records in other accidents?
- **Motivation / previous evidence:** The rider-profile analysis shows A's largest named age band is 25–29 (142/959; 14.81%), while men account for 731/959 A records (76.23%). C has 3,711/31,795 `Desconocido` age values (11.67%) and 3,656/31,795 `Desconocido` sex values (11.50%). These are separate marginals and do not establish which age/sex combinations are most represented.
- **Groups and unit:** Person records; A (cyclists) vs C (people in other accidents). Denominator for each cell share: the full person-record total for that group (A=959, C=31,795).
- **Variables / handling:** `rango_edad` × `sexo`; retain `Desconocido` and missing as distinct categories and merge or clearly mark sparse cells (suggested threshold: fewer than 10 records).
- **Method / visualization:** Two aligned heatmaps, one per group, with a shared color scale showing each age/sex cell's share of its group's full denominator; include cell counts in hover text or labels. A separate count/unknown annotation should preserve visibility into unknowns.
- **What it could reveal:** Whether the observed male majority is distributed broadly across age ranges or concentrated in particular age/sex cells.
- **Limitations:** This remains compositional description of police-recorded person records, not population prevalence, cycling propensity, or risk. Unknown values and retained exact duplicate rows affect interpretation; sparse cells should not be over-read.

## PROP-006 — Describe recorded injury severity across age ranges

**Priority: Medium** — Severity is central to the project, and the newly completed age profile makes a focused demographic cross-tab feasible, but missingness and sparse cells limit certainty.

- **Question / tentative expectation:** How does the distribution of *recorded* injury severity vary across age ranges for A versus C?
- **Motivation / previous evidence:** The current severity analyses compare A and C overall and by accident type/weather, while the rider-profile analysis gives age distributions but does not cross age with severity. Missing severity is 14.39% in A and 45.28% in C.
- **Groups and unit:** Person records; A vs C. Report the total records by group-age cell, severity-missing count/share for that cell, and the valid-severity denominator for each severity distribution.
- **Variables / handling:** `rango_edad`, `lesividad`, and group flags. Keep `Desconocido` and missing age separate. Merge age bands with fewer than 10 total records within a group where adjacent bands can be combined transparently; mark severity cells with fewer than 10 valid records rather than implying stable percentages.
- **Method / visualization:** Faceted heatmaps by group, with age bands on one axis and ordered severity categories on the other; encode within-age severity shares among non-missing severity records and expose counts/denominators in hover text. Pair with a compact missing-severity-by-age plot or table.
- **What it could reveal:** Which age bands have different observed severity compositions, and whether such patterns coincide with age-specific severity missingness.
- **Limitations:** This is descriptive and conditional on severity being recorded. Differential missingness (particularly in C), sparse cells, unresolved exact duplicates, and the absence of exposure data prevent risk, causal, or population-level conclusions.

## Selection

Which proposal, if any, do you approve for execution? None of these analyses has been run.
