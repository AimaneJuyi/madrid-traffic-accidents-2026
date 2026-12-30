# Ejemplo de consulta
## Pregunta
¿Cómo de graves son las lesiones de los ciclistas, incluyendo los datos que faltan?
## SQL
```sql
SELECT COALESCE(lesividad, 'Sin dato') AS lesividad,
       COUNT(*) AS ciclistas,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS pct
FROM accidents
WHERE is_cyclist
GROUP BY 1
ORDER BY ciclistas DESC;
```
## Visualización recomendada
Gráfico de barras horizontales.
