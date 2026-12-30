# Ejemplo de consulta
## Pregunta
¿Qué edad tienen los ciclistas?
## SQL
```sql
SELECT rango_edad,
       COUNT(*) AS ciclistas,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS pct
FROM accidents
WHERE is_cyclist
GROUP BY rango_edad
ORDER BY ciclistas DESC;
```
## Visualización recomendada
Gráfico de barras por tramo de edad.
