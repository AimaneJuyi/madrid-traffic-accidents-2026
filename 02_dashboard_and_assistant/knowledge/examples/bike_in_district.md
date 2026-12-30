# Ejemplo de consulta
## Pregunta
¿Cuántos accidentes con bicicleta hubo en el distrito Centro?
## SQL
```sql
SELECT COUNT(DISTINCT num_expediente) AS accidentes_bici
FROM accidents
WHERE is_bicycle_accident AND distrito = 'CENTRO';
```
## Visualización recomendada
Tarjeta con un solo número.
