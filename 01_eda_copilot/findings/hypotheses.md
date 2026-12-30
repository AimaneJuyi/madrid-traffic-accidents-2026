# Registro de hipótesis

| ID | RQ vinculada | Hipótesis / expectativa | Estado | Evidencia | Fecha |
|---|---|---|---|---|---|
| HYP-001 | RQ-001 | Bicycle accidents concentrate in daytime and in warmer months | No evaluable | "Daytime" and "warmer months" have no operational definition, and coverage stops in August. Observed: hour peak 18:00 (bicycle) vs 14:00 (others); leading month June. INS-005; `reports/rq001_rq002_summary.json` | 2026-11-04 |
| HYP-002 | RQ-002 | Bicycle accidents are more frequent in central than in peripheral districts | No evaluable | No central/peripheral classification was defined. Observed: Centro has the highest bicycle share (81/771, 10.51%). INS-006; `reports/rq002_district_counts_and_shares.csv` | 2026-11-04 |
| HYP-003 | RQ-003 | The distribution of injury severity differs between cyclists and other people | Validado (solo descriptivamente) | "No medical assistance" is 15.96% of recorded severity for cyclists vs 63.62% for people in other accidents. Severity is missing for 14.39% of cyclists and 45.28% of others, so observed shares may be biased. INS-007; `reports/rq003_severity_summary.json` | 2026-11-04 |
| HYP-004 | RQ-004 | Falls are a larger share of bicycle accidents than of other accidents | Validado | Falls: 315/860 (36.63%) in bicycle accidents vs 915/13,528 (6.76%) in others. Descriptive, not exposure-adjusted. INS-008; `reports/rq004_rq005_summary.json` | 2026-11-04 |
| HYP-005 | RQ-005 | Cyclists are mostly men and concentrated in a few age ranges | No evaluable (hipótesis compuesta) | Male majority observed (731/959, 76.23% vs 59.37%); "a few age ranges" has no threshold (most frequent: 25-29, 14.81%). INS-008; `reports/rq004_rq005_summary.json` | 2026-11-04 |

Estados válidos: Propuesto · Ejecutado · Validado · Descartado · No evaluable.

"No evaluable" does not mean the hypothesis is false: it means it could not be tested as it was written.