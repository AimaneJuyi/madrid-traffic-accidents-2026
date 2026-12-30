# Ejemplo de consulta
## Pregunta
¿Cuántos ciclistas eran menores de 15 años?
## SQL
```sql
SELECT COUNT(*) AS ciclistas
FROM accidents
WHERE is_cyclist AND age_max <= 14;
```
## Visualización recomendada
Tarjeta con un solo número.
