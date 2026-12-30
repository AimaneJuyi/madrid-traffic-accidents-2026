# Indicador: porcentaje de accidentes en fin de semana
## Descripción
Parte de los accidentes de un grupo que ocurren en sábado o domingo: 30,0 % en bicicleta frente a 23,3 % en los demás.
## Fórmula SQL
100.0 * COUNT(DISTINCT CASE WHEN is_weekend THEN num_expediente END) / COUNT(DISTINCT num_expediente)
## Tabla
accidents
## Unidad
Porcentaje de accidentes.
## Restricciones
Contar accidentes. Un fin de semana tiene 2 días y la semana laborable 5: comparar porcentajes, no totales.
