# Ejemplo de consulta
## Pregunta
¿A qué hora ocurren más accidentes con bicicleta?
## SQL
```sql
SELECT hour, COUNT(DISTINCT num_expediente) AS accidentes
FROM accidents
WHERE is_bicycle_accident
GROUP BY hour
ORDER BY hour;
```
## Visualización recomendada
Gráfico de líneas por hora.
