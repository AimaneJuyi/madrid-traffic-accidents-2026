# Ejemplo de consulta
## Pregunta
¿Cuántos accidentes con bicicleta hubo?
## SQL
```sql
SELECT COUNT(DISTINCT num_expediente) AS accidentes_bici
FROM accidents
WHERE is_bicycle_accident;
```
## Visualización recomendada
Tarjeta con un solo número.
