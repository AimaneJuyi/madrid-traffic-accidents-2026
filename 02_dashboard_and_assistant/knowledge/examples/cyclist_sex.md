# Ejemplo de consulta
## Pregunta
¿Cuál es el sexo de los ciclistas?
## SQL
```sql
SELECT sexo,
       COUNT(*) AS ciclistas,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS pct
FROM accidents
WHERE is_cyclist
GROUP BY sexo
ORDER BY ciclistas DESC;
```
## Visualización recomendada
Gráfico de barras.
