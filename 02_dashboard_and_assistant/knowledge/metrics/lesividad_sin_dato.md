# Indicador: lesividad con datos faltantes
## Descripción
Distribución de la gravedad de las lesiones de las personas, mostrando los datos que faltan. Faltan el 14,39 % de los ciclistas frente al 45,28 % de las personas de otros accidentes.
## Fórmula SQL
COALESCE(lesividad, 'Sin dato') agrupado y dividido entre COUNT(*) del grupo.
## Tabla
accidents
## Unidad
Porcentaje de personas.
## Restricciones
Contar personas (COUNT(*)). No eliminar los NULL.
