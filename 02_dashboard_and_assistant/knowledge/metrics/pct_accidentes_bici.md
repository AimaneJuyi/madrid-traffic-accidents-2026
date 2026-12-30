# Indicador: porcentaje de accidentes con bicicleta
## Descripción
Parte de los accidentes de un conjunto (por ejemplo un distrito) que implican una bicicleta. Centro es el distrito más alto, 10,51 %.
## Fórmula SQL
100.0 * COUNT(DISTINCT CASE WHEN is_bicycle_accident THEN num_expediente END) / COUNT(DISTINCT num_expediente)
## Tabla
accidents
## Unidad
Porcentaje de accidentes.
## Restricciones
Es una proporción de accidentes, no un riesgo ni una tasa por ciclista.
