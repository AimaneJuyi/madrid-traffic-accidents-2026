# Regla: bicicletas y ciclistas
## Accidente con bicicleta
is_bicycle_accident = TRUE. Es una propiedad del accidente: todas las personas de ese accidente tienen TRUE. Usar para preguntas sobre accidentes con bicicleta: WHERE is_bicycle_accident.
## Ciclista
is_cyclist = TRUE. Es la persona que va en bicicleta. Usar para preguntas sobre quién va en bici (sexo, edad, lesividad de los ciclistas): WHERE is_cyclist.
## Resto de accidentes
Los otros accidentes son is_bicycle_accident = FALSE. Comparar bicicleta contra otros con GROUP BY is_bicycle_accident.
## Sinónimos
Bici, bicicleta, ciclista, ciclistas, bike, cyclist, accidentes de bicicleta, otros accidentes.
