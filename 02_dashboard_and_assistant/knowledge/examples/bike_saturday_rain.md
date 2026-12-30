# Ejemplo de consulta
## Pregunta
¿Cuántos accidentes con bicicleta hubo en sábado con lluvia?
## SQL
```sql
SELECT COUNT(DISTINCT num_expediente) AS accidentes_bici
FROM accidents
WHERE is_bicycle_accident AND weekday = 'Saturday' AND is_rain;
```
## Visualización recomendada
Tarjeta con un solo número.
