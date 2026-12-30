# Ejemplo de consulta
## Pregunta
¿Con qué tiempo atmosférico ocurren los accidentes con bicicleta?
## SQL
```sql
SELECT COALESCE(estado_meteorologico, 'Sin dato') AS tiempo,
       COUNT(DISTINCT num_expediente) AS accidentes
FROM accidents
WHERE is_bicycle_accident
GROUP BY 1
ORDER BY accidentes DESC;
```
## Visualización recomendada
Gráfico de barras.
