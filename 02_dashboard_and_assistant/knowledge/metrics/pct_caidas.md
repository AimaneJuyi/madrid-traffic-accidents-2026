# Indicador: porcentaje de caídas
## Descripción
Porcentaje de accidentes de un grupo que son caídas. Es el resultado más claro: 36,63 % en accidentes con bicicleta frente a 6,76 % en los demás.
## Fórmula SQL
100.0 * COUNT(DISTINCT CASE WHEN tipo_accidente = 'Caída' THEN num_expediente END) / COUNT(DISTINCT num_expediente)
## Tabla
accidents
## Unidad
Porcentaje de accidentes.
## Restricciones
Contar accidentes, no personas. Agrupar por is_bicycle_accident para comparar.
