# Ejemplo de consulta
## Pregunta
¿Qué porcentaje de los accidentes son caídas en los accidentes con bicicleta frente a los demás?
## SQL
```sql
SELECT is_bicycle_accident,
       ROUND(100.0 * COUNT(DISTINCT CASE WHEN tipo_accidente = 'Caída' THEN num_expediente END)
             / COUNT(DISTINCT num_expediente), 2) AS pct_caidas
FROM accidents
GROUP BY is_bicycle_accident
ORDER BY is_bicycle_accident DESC;
```
## Visualización recomendada
Gráfico de barras con dos barras.
