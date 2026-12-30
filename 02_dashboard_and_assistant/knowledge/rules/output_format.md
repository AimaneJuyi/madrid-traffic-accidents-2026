# Regla: formato de las consultas
## Regla
Una sola consulta SELECT para DuckDB sobre la tabla accidents. Redondear porcentajes con ROUND(..., 2). Dar alias claros a las columnas (por ejemplo accidentes, ciclistas, pct). Ordenar el resultado con ORDER BY.
## Booleanos
is_bicycle_accident, is_cyclist e is_weekend son BOOLEAN: usar WHERE is_cyclist o WHERE NOT is_weekend.
## Horas
hour va de 0 a 23: para "a las 18:00" usar hour = 18.
## Sinónimos
Formato, porcentaje, ordenar, redondear.
