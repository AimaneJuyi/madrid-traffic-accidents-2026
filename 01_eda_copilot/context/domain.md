# Contexto del dominio
## Environment and Terminology
[Traffic accidents in the city of Madrid registered by the Municipal Police and published on the Madrid City Council open data portal (datos.madrid.es). The analysis compares two files: the general traffic accident details and the bicycle-involved accident file. Each row corresponds to a person involved in an accident, not a complete accident.]

## Conceptos importantes
| Término | Definición operacional | Fuente |
|---|---|---|
| [Accident  ] | [ Traffic event registered by the Municipal Police and identified by num_expediente ] | [ Madrid open Data portal ] |
| [Person Involved] | [Each driver, passenger, or pedestrian registered in an accident; one row of the dataset ] | [ Madrid open data portal ] |
| [ num_expediente] | [Police report identifier; repeated across all rows of the same accident] | [Madrid open data portal] |
| [Bicycle Accident] | [Accident in which at least one bicycle is involved; appears in the bicycle file] | [Madrid open data portal] |
| [Injury Severity (Lesividad)] | [Severity of the injury of the person involved (e.g., no assistance required, medical assistance, hospitalization under or over 24h, deceased)] | [Madrid open data portal] |
| [UTM Coordinates] | [X and Y coordinates of the accident in the UTM system, used to locate it on a map] | [Madrid open data portal] |

## Domain Assumptions and Constraints
The bicycle file appears to be a subset of the general file (same columns and same num_expediente values); this will be verified during initial profiling.
Only accidents registered by the Municipal Police are collected; unregistered accidents or those handled by other emergency services do not appear.
Data is updated monthly, so the time period covered is partial.
Missing values or "Unknown" (Desconocido) entries may exist in variables such as age, sex, or injury severity.

## Interpretations to Avoid
[PENDIENTE: confusiones frecuentes, limitaciones conocidas]
