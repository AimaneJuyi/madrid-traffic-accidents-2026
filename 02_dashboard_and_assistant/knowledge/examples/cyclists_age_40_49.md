# Ejemplo de consulta
## Pregunta
¿Cuántos ciclistas tenían entre 40 y 49 años?
## SQL
```sql
SELECT COUNT(*) AS ciclistas
FROM accidents
WHERE is_cyclist AND age_min >= 40 AND age_max <= 49;
```
## Visualización recomendada
Tarjeta con un solo número.
