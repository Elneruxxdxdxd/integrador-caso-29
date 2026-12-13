# Misión 7. Calidad

## 1. Indicadores antes y después

**Proceso a mano que se cronometra (5 registros):** tomar 5 lecturas del archivo (filas de S02 del 5 de diciembre de 13:00 a 13:40), buscar en qué nave y cultivo está el sensor, buscar el rango del cultivo, decidir si está fuera de rango y si lleva más de 30 min, y escribir el correo al encargado.

> ⏱ **Pendiente de medir:** la columna «Antes» se llena con el cronómetro. Una persona hace el proceso a mano con las 5 filas y otra (de otro equipo) cronometra; se repite 3 veces y se anota el promedio. La columna «Después» se mide igual: desde el commit del archivo hasta que llega el correo.

| Indicador | Antes (a mano) | Después (automatizado) | Cómo se midió |
|---|---|---|---|
| Tiempo por operación: revisar 5 lecturas y avisar | ⏱ ___ min ___ s (promedio de 3) | Script: menos de 0.2 s por corrida con las 1,666 filas. Del commit al correo: ⏱ ___ min | A mano: cronómetro del celular. Script: `python flujo/monitor.py alertas --sin-correo`, 3 corridas de la versión corregida: 0.144, 0.184 y 0.147 s (antes de la corrección: 0.092, 0.092 y 0.099 s). Del commit al correo: cronómetro |
| Errores: situaciones mal detectadas (alertas que faltan o sobran) con los datos de prueba | ⏱ ___ de 7 | 0 de 7 | Las 7 situaciones sembradas en [6-flujo.md](6-flujo.md#resultado-con-nuestros-datos-de-prueba), comparando lo esperado con lo obtenido |
| Propio del caso: tiempo máximo que un problema pasa sin que el encargado se entere | ≈ 11 h (nadie revisa de 20:00 a 7:00) | Por diseño ≈ 1 h 30 min (30 min del límite + hasta 1 h para la siguiente corrida). **Observado:** GitHub retrasó corridas programadas varias horas (ver [evidencias](evidencias/README.md#ejecuciones-programadas-del-8-al-12-de-diciembre)). Al subir un archivo nuevo: ⏱ ___ min | Horario actual del encargado contra el horario del workflow (`cron: "7 * * * *"`) y contra las horas reales de ejecución en Actions |

## 2. Pruebas de los requisitos

Las pruebas automáticas corren solas con cada cambio al código (workflow [Pruebas](.github/workflows/pruebas.yml)); localmente: `python -m unittest discover -s pruebas -v`. Resultado de la versión corregida: **19 de 19 pruebas pasan** (10 originales + 9 de la corrección del reloj). La ejecución en Actions está en [evidencias](evidencias/README.md#ejecuciones-de-la-versión-corregida).

| Prueba | Requisito | Datos de entrada | Esperado | Obtenido | Pasa |
|---|---|---|---|---|---|
| P1 | RF1 | `datos/lecturas.csv` (1,666 filas) | 1,663 lecturas usadas | 1,663 | ✅ |
| P2 | RF1 | `test_rf1_lee_todas_las_lecturas`: 12 filas de S01 y S03 | 12 lecturas | 12 | ✅ |
| P3 | RF2 | `test_rf2_fuera_de_rango_mas_de_30_min_avisa`: S01 a 31 °C de 8:00 a 8:30, vuelve a 25 °C a las 8:40 | 1 alerta de 40 min | 1 alerta de 40 min | ✅ |
| P4 | RF2 | `test_rf2_fuera_de_rango_30_min_o_menos_no_avisa`: S01 a 31 °C de 8:00 a 8:20, vuelve a las 8:30 | Ninguna alerta | Ninguna | ✅ |
| P5 | RF2 | `datos/lecturas.csv` con `--ahora "2026-12-06 23:50"` | Alertas de S02, S03 y S05; ninguna de S01 | S02 (50 min), S03 (70 min), S05 (60 min); S01 sin alerta | ✅ |
| P6 | RF3 | `test_rf3_cada_cultivo_tiene_su_rango`: 27.5 °C por 1 h en S01 (jitomate) y S05 (fresa) | Alerta solo en S05 | Solo S05 | ✅ |
| P7 | RF4 | `test_rf4_sensor_que_deja_de_enviar`: S03 manda 2 h, S04 solo 30 min; ahora = 10:00 | Alerta de S04 «sigue activa» | Alerta de S04 activa | ✅ |
| P8 | RF4 | `test_rf4_hueco_en_medio_avisa`: S03 de 8:00 a 8:20 y de 9:00 a 9:20 | 1 alerta cerrada | 1 alerta cerrada | ✅ |
| P9 | RF4 | `datos/lecturas.csv` con `--ahora "2026-12-06 23:50"` | Alertas de S04 (activa) y S06 (hueco 5 dic) | S04 desde 14:10 activa; S06 de 19:50 a 21:10 | ✅ |
| P10 | RF5 | `test_rf5_datos_con_error_no_detienen_el_proceso`: `ERR`, `-999`, `150`, fecha mala, sensor S77, fila vacía | No falla; ≥ 5 filas reportadas; S77 desconocido | No falla; filas reportadas; S77 detectado | ✅ |
| P11 | RF5 | `test_rf5_formatos_alternos`: `07/12/2026 08:00,s01,"24,5",70` | Fecha leída, sensor S01, 24.5 °C | Igual | ✅ |
| P12 | RF6 | `test_rf6_no_repite_alertas_ya_enviadas` | La alerta ya avisada no vuelve a salir | No vuelve a salir | ✅ |
| P13 | RF6 | Correr dos veces el flujo con el mismo archivo (en Actions) | 2.ª corrida: «nuevas: 0», sin correo | «alertas detectadas: 5 \| nuevas: 0», sin correo ([ejecución](evidencias/README.md)) | ✅ |
| P14 | RF7 | `test_rf7_reporte_diario`: S01 con 20, 25, 30 y 35 °C | mín 20, prom 27.5, máx 35; 75 % de lecturas en rango | Igual | ✅ |
| P15 | RF7 | `datos/lecturas.csv`, `reporte --fecha 2026-12-06` | 6 sensores, S01 con 144 lecturas, 3 alertas del día | 6 sensores, 144 lecturas, 3 alertas | ✅ |
| P16 | RNF1 | Laptop apagada durante 3 horas | 3 ejecuciones con evento `schedule` en Actions | Del 7 al 12 dic hubo 14 ejecuciones `schedule` exitosas en servidores de GitHub ([lista](evidencias/README.md#ejecuciones-programadas-del-8-al-12-de-diciembre)), pero no 3 seguidas en 3 horas: GitHub omitió la mayoría de las corridas horarias | ⚠️ Corre en la nube; la frecuencia no la garantiza GitHub |
| P17 | RNF2 | Buscar en el repositorio el correo del encargado y la contraseña de aplicación | No aparecen | No aparecen: el código solo lee `os.environ` | ✅ |
| P18 | RNF3 | Subir 3 veces un archivo a `datos/` y cronometrar hasta el correo | Menos de 5 min cada vez | ⏱ pendiente de medir con cronómetro | ⏳ |
| P19 | RF4 | `test_rf4_archivo_congelado_avisa_de_todos`: los 6 sensores hasta las 12:00, ahora 13:07 | 6 alertas activas de 67 min | 6 alertas de 67 min | ✅ |
| P20 | RF4 | `test_rf4_cae_un_sensor_y_los_demas_siguen`: S04 se calla a las 12:00, los demás siguen hasta las 13:00 | Solo S04 (67 min) | Solo S04 | ✅ |
| P21 | RF4 | `test_rf4_cae_el_ultimo_sensor_en_enviar`: S06 manda la última lectura (12:10), ahora 12:45 | Alerta de S06 (35 min) | S06, 35 min | ✅ |
| P22 | RF4 | `test_rf4_exactamente_30_min_no_avisa`: última lectura 12:00, ahora 12:30 | Ninguna alerta | Ninguna | ✅ |
| P23 | RF4 | `test_rf4_archivo_vacio_avisa_de_todos` | 6 alertas activas | 6 | ✅ |
| P24 | RF4 | `test_rf4_todas_las_lecturas_invalidas_avisa_de_todos`: 6 filas con `ERR` y vacío | 6 alertas | 6 | ✅ |
| P25 | RF4 | `test_rf4_prueba_historica_ignora_lecturas_posteriores`: lecturas hasta las 15:00, ahora 12:00 | Ninguna alerta | Ninguna | ✅ |
| P26 | RF7 | `test_rf7_dia_del_reporte_segun_hora_de_corte`: 20:53, 20:52 y 7:42 del día siguiente | 7 dic, 6 dic y 7 dic | Igual | ✅ |
| P27 | RF7 | `test_rf7_dia_sin_datos_no_repite_un_reporte_viejo`: datos solo del 7 dic, reporte el 9 dic a las 21:00 | `reporte-2026-12-09`, 0 lecturas, 1 alerta sin datos por sensor y la nota «No llegó ninguna lectura útil» | Igual | ✅ |
| P28 | RF1 | Historial de Actions del 8 al 12 dic | Una ejecución por hora | 9 ejecuciones de *Vigilar sensores* en ≈ 115 horas | ⚠️ Límite de GitHub, documentado en [6-flujo.md](6-flujo.md#límites-conocidos); el disparo por `push` sí es inmediato |

## 3. Revisión de código

> Autorrevisión hecha antes de la entrega, más el defecto que encontró la revisión docente del 9 de diciembre. Como trabajo solo, **falta intercambiar la revisión con otro equipo**: lo que encuentren se anota en la tabla de revisión cruzada de abajo, se corrige y se registra el commit.

| Revisión | Sí / No | Dónde (archivo y línea) | Commit de la corrección |
|---|---|---|---|
| Hay lógica repetida en dos o más lugares | Sí | `flujo/monitor.py`, líneas 317, 323 y 327 (en `e0e2225`): la alerta de «sensor sin datos» se armaba igual en 3 lugares | `8e0e72b` (una sola función `alerta` dentro de `detectar_sin_datos`) |
| Hay archivos o código que no se usan | No | Se revisó cada archivo contra la tabla de [6-flujo.md](6-flujo.md#qué-hay-en-el-repositorio); los `__pycache__` quedan fuera con `.gitignore` | — |
| Las versiones del archivo coinciden con la ficha del stack | Sí | `flujo/.python-version` = 3.12.8, igual que la ficha; acciones `checkout@v4` y `setup-python@v5` iguales | — |
| Hay páginas web, HTML o archivos de interfaz que el proyecto no pide | No | El resultado llega por correo, CSV y Markdown | — |
| Hay contraseñas o datos fijos escritos dentro del código | No | Correo y contraseña vienen de GitHub Secrets; rangos, 30 min y servidor de correo están en `config/` | — |
| Otros defectos encontrados al revisar | Sí | `flujo/monitor.py`, línea 227 (en `e0e2225`): una fila con temperatura `ERR` pero humedad buena no aparecía en el reporte | `578ed70` |
| | Sí | `flujo/monitor.py`, línea 413 (en `e0e2225`): al probar con `--sin-correo` las alertas quedaban marcadas como enviadas y luego no se avisaban | `a5648ef` |
| | Sí | `flujo/monitor.py`, líneas 301–332 (en `a891413`): `detectar_sin_datos` medía los 30 min contra la última lectura del archivo; si el archivo dejaba de actualizarse no avisaba. Líneas 452–459: sin `--fecha`, el reporte tomaba el último día del archivo y repetía el del 6 de diciembre. Encontrado en la revisión docente del 9 dic y confirmado en los registros de Actions | `906e731` |

### Revisión cruzada (otro equipo)

> **Pendiente.** Revisor: ______________ (equipo / caso ___) · Fecha: ________. El revisor llena una fila por cada punto; las correcciones se suben con su commit.

| Revisión | Sí / No | Dónde (archivo y línea) | Commit de la corrección |
|---|---|---|---|
| Hay lógica repetida en dos o más lugares | | | |
| Hay archivos o código que no se usan | | | |
| Las versiones del archivo coinciden con la ficha del stack | | | |
| Hay páginas web, HTML o archivos de interfaz que el proyecto no pide | | | |
| Hay contraseñas o datos fijos escritos dentro del código | | | |
| Otros defectos encontrados | | | |
