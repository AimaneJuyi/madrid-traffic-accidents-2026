# Ejemplo de consulta
## Pregunta
¿Qué distritos tienen mayor proporción de accidentes con bicicleta?
## SQL
```sql
SELECT distrito,
       ROUND(100.0 * COUNT(DISTINCT CASE WHEN is_bicycle_accident THEN num_expediente END)
             / COUNT(DISTINCT num_expediente), 2) AS pct_bici
FROM accidents
GROUP BY distrito
ORDER BY pct_bici DESC;
```
## Visualización recomendada
Gráfico de barras horizontales ordenado.
