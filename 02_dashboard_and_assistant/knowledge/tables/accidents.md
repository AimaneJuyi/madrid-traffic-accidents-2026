# Tabla: accidents
## Descripción
Accidentes de tráfico de Madrid, enero a agosto de 2026 (registros de la policía municipal). Única tabla de la base de datos.
## Granularidad
UNA FILA POR PERSONA implicada, NO una fila por accidente. Un accidente con 3 personas ocupa 3 filas con el mismo num_expediente.
## Atributos
- num_expediente VARCHAR: identificador del accidente (se repite en cada persona del accidente).
- fecha DATE: fecha del accidente.
- hour INTEGER: hora del accidente, de 0 a 23.
- weekday VARCHAR: día de la semana en inglés (Monday ... Sunday).
- month INTEGER: mes, de 1 (enero) a 8 (agosto).
- is_weekend BOOLEAN: TRUE si es sábado o domingo.
- cod_distrito INTEGER, distrito VARCHAR: distrito de Madrid, en mayúsculas.
- tipo_accidente VARCHAR: tipo de accidente (igual para todas las personas del accidente).
- estado_meteorologico VARCHAR: tiempo atmosférico.
- is_rain BOOLEAN: TRUE si llovía (lluvia débil o intensa). Úsalo para "con lluvia".
- tipo_vehiculo VARCHAR: vehículo de la persona.
- tipo_persona VARCHAR: Conductor, Pasajero o Peatón.
- rango_edad VARCHAR: tramo de edad de la persona (texto).
- age_min INTEGER, age_max INTEGER: edad mínima y máxima del tramo de edad (NULL si Desconocido). Úsalos para filtrar por edad.
- sexo VARCHAR: Hombre, Mujer o Desconocido.
- lesividad VARCHAR: gravedad de la lesión de la persona; NULL si no hay dato.
- positiva_alcohol VARCHAR: 'S' o 'N'.
- is_bicycle_accident BOOLEAN: TRUE en todas las filas de un accidente que implica una bicicleta.
- is_cyclist BOOLEAN: TRUE solo en la fila de la persona que va en bicicleta.
- x_utm DOUBLE, y_utm DOUBLE: coordenadas UTM.
## Relaciones
Tabla única, sin claves foráneas.
## Sinónimos
Accidentes, siniestros, tráfico, personas implicadas, involucrados, accidents, crashes.
