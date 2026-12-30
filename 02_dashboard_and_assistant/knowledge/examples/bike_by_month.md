# Ejemplo de consulta
## Pregunta
¿Cuántos accidentes con bicicleta hubo en cada mes?
## SQL
```sql
SELECT month, COUNT(DISTINCT num_expediente) AS accidentes
FROM accidents
WHERE is_bicycle_accident
GROUP BY month
ORDER BY month;
```
## Visualización recomendada
Gráfico de líneas por mes.
