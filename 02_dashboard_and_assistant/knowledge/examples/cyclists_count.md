# Ejemplo de consulta
## Pregunta
¿Cuántos ciclistas se vieron implicados en accidentes?
## SQL
```sql
SELECT COUNT(*) AS ciclistas
FROM accidents
WHERE is_cyclist;
```
## Visualización recomendada
Tarjeta con un solo número.
