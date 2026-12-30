# Ejemplo de consulta
## Pregunta
¿Cuántos accidentes con bicicleta hubo con tiempo despejado?
## SQL
```sql
SELECT COUNT(DISTINCT num_expediente) AS accidentes_bici
FROM accidents
WHERE is_bicycle_accident AND estado_meteorologico = 'Despejado';
```
## Visualización recomendada
Tarjeta con un solo número.
