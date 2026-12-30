# Indicador: perfil del ciclista
## Descripción
Sexo y edad de las personas que van en bicicleta. El 76,23 % son hombres y la mayoría tiene entre 25 y 34 años.
## Fórmula SQL
COUNT(*) agrupado por sexo o por rango_edad con WHERE is_cyclist.
## Tabla
accidents
## Unidad
Número de personas y porcentaje.
## Restricciones
Contar personas, no accidentes. Filtrar siempre con is_cyclist.
