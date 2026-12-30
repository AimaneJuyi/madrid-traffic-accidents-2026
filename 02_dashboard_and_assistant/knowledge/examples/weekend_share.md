# Ejemplo de consulta
## Pregunta
¿Qué porcentaje de los accidentes ocurre en fin de semana, con bicicleta frente a los demás?
## SQL
```sql
SELECT is_bicycle_accident,
       ROUND(100.0 * COUNT(DISTINCT CASE WHEN is_weekend THEN num_expediente END)
             / COUNT(DISTINCT num_expediente), 2) AS pct_fin_de_semana
FROM accidents
GROUP BY is_bicycle_accident
ORDER BY is_bicycle_accident DESC;
```
## Visualización recomendada
Gráfico de barras con dos barras.
