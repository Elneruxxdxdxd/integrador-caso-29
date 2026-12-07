# Misión 3. Requisitos

Todos los criterios se prueban con el archivo [datos/lecturas.csv](datos/lecturas.csv) (datos inventados: 6 sensores, 5 y 6 de diciembre, una lectura cada 10 min, con errores a propósito) o con las pruebas automáticas de [pruebas/test_monitor.py](pruebas/test_monitor.py). El resultado de cada prueba está en [7-calidad.md](7-calidad.md).

## Requisitos funcionales

| ID | Requisito | Se cumple si... | Prioridad |
|---|---|---|---|
| RF1 | Cada hora, y cada vez que se sube un archivo a `datos/`, el sistema lee todas las lecturas de los sensores (fecha y hora, sensor, temperatura y humedad) | Con el archivo de prueba de 1,666 filas registra 1,663 lecturas (solo descarta la fila con fecha ilegible, la del sensor desconocido S99 y una fila repetida) y en el historial de Actions aparece una ejecución por hora | Debe |
| RF2 | Si la temperatura o la humedad de un sensor sale del rango de su cultivo **por más de 30 minutos**, el sistema avisa al encargado por correo con el sensor, la nave, el cultivo, desde cuándo y el valor más alejado | Con el archivo de prueba llegan los avisos de S02 (humedad, 50 min), S03 (temperatura, 70 min) y S05 (temperatura, 60 min), y **no** llega aviso de S01, que estuvo fuera solo 20 min | Debe |
| RF3 | **Restricción del caso:** cada cultivo tiene sus propios rangos de temperatura y humedad, que se leen de `config/cultivos.csv` | Una lectura de 27.5 °C durante 1 hora genera aviso en el sensor de fresa (máx. 26 °C) y no en el de jitomate (máx. 30 °C) | Debe |
| RF4 | **Restricción del caso:** si un sensor pasa más de 30 minutos sin mandar un dato útil (dejó de enviar o manda valores vacíos o imposibles), el sistema avisa al encargado | Con el archivo de prueba llega el aviso de S04 «sigue activa» desde las 14:10 del 6 de diciembre y el de S06 por el hueco de 19:50 a 21:10 del 5 de diciembre | Debe |
| RF5 | El sistema sigue funcionando aunque el archivo traiga errores: valores vacíos, texto (`ERR`), valores imposibles (-999 °C, 150 %), fechas ilegibles, filas repetidas, coma decimal, separador `;` o sensores que no están dados de alta | Con el archivo de prueba el proceso termina sin fallar y el reporte lista las 6 filas con datos inválidos (incluida la del sensor desconocido S99) | Debe |
| RF6 | Cada alerta se avisa una sola vez, aunque el flujo vuelva a correr cada hora con el mismo archivo | Al correr el flujo dos veces seguidas con el mismo archivo, la segunda corrida dice «nuevas: 0» y no manda correo | Debe |
| RF7 | Todos los días a las 20:53 (hora del centro de México) el sistema arma el reporte diario: por sensor, número de lecturas, temperatura y humedad mínima, promedio y máxima, porcentaje del tiempo en rango y alertas del día; lo envía al encargado con un CSV adjunto y lo guarda en `reportes/` | Con el archivo de prueba el reporte del 6 de diciembre tiene 6 sensores, S01 con 144 lecturas, 3 alertas del día y el archivo `reportes/reporte-2026-12-06.md` en el repositorio | Debe |

## Requisitos no funcionales

| ID | Requisito | Se cumple si... | Prioridad |
|---|---|---|---|
| RNF1 | El flujo corre en la nube, sin que ninguna computadora del equipo esté encendida | Con la laptop apagada, el historial de Actions muestra ejecuciones con el evento `schedule` y el encargado recibe el correo | Debe |
| RNF2 | Contraseñas y correos no están en el código: viven en GitHub Secrets | Al buscar en el repositorio la contraseña de aplicación y el correo del encargado no aparecen en ningún archivo | Debe |
| RNF3 | Desde que se sube un archivo nuevo a `datos/` hasta que llega el correo de alerta pasan menos de 5 minutos | Cronometrado con 3 archivos subidos: los 3 correos llegan en menos de 5 min | Debería |
