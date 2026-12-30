# Regla: valores concretos (días, lluvia, edades)
## Días concretos
Para un día concreto usar weekday en inglés: lunes 'Monday', martes 'Tuesday', miércoles 'Wednesday', jueves 'Thursday', viernes 'Friday', sábado 'Saturday', domingo 'Sunday'. is_weekend solo sirve para "fin de semana" (sábado y domingo juntos), nunca para un solo día.
## Lluvia
Para "con lluvia", "lloviendo" o "bajo la lluvia" usar la columna is_rain (WHERE is_rain). No existe el valor 'Lluvia' en estado_meteorologico.
## Edades
Para filtrar por edad usar las columnas numéricas age_min y age_max, nunca rango_edad con un texto inventado.
- entre X y Y años: age_min >= X AND age_max <= Y
- menores de N años: age_max < N (menores de 18: age_max <= 17)
- mayores de N años: age_min >= N (mayores de 65: age_min >= 65)
## Alcohol
positiva_alcohol = 'S' (positivo) o 'N' (negativo).
## Sinónimos
Sábado, domingo, lunes, llueve, lluvia, entre X y Y años, mayores de, menores de, niños, jóvenes, mayores, positivo en alcohol.
