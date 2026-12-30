# Regla: datos faltantes
## Regla
Hay valores NULL en lesividad (muchos), estado_meteorologico, tipo_vehiculo y algunos otros campos. No se eliminan: se muestran como categoría propia 'Sin dato' con COALESCE(columna, 'Sin dato').
## Porcentajes
Los porcentajes se calculan sobre todas las filas del grupo, incluidos los NULL, para que el dato faltante sea visible.
## Sinónimos
Valores perdidos, nulos, missing, sin dato, desconocido.
