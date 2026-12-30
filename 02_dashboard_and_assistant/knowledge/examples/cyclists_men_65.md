# Ejemplo de consulta
## Pregunta
¿Cuántos ciclistas hombres eran mayores de 65 años?
## SQL
```sql
SELECT COUNT(*) AS ciclistas
FROM accidents
WHERE is_cyclist AND sexo = 'Hombre' AND age_min >= 65;
```
## Visualización recomendada
Tarjeta con un solo número.
