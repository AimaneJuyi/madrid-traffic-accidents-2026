# Regla: unidades de conteo (accidentes vs personas)
## Regla
Cada fila es una persona. Para contar ACCIDENTES usar COUNT(DISTINCT num_expediente). Para contar PERSONAS usar COUNT(*). Nunca usar COUNT(*) para contar accidentes.
## Porcentajes por accidente
El denominador es COUNT(DISTINCT num_expediente). Ejemplo: porcentaje de caídas = accidentes con tipo_accidente = 'Caída' dividido entre todos los accidentes del grupo.
## Qué cuenta qué
Hora, día, mes, distrito, tipo de accidente y tiempo atmosférico son propiedades del accidente: contar accidentes. Edad, sexo y lesividad son propiedades de la persona: contar personas.
## Sinónimos
Cuántos accidentes, cuántas personas, número de siniestros, recuento, count.
