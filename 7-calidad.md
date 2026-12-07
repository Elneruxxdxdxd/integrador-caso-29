# Misión 7. Calidad

## 1. Indicadores antes y después

**Proceso a mano que se cronometra (5 registros):** tomar 5 lecturas del archivo (filas de S02 del 5 de diciembre de 13:00 a 13:40), buscar en qué nave y cultivo está el sensor, buscar el rango del cultivo, decidir si está fuera de rango y si lleva más de 30 min, y escribir el correo al encargado.

> ⏱ **Pendiente de medir:** la columna «Antes» se llena con el cronómetro. Una persona hace el proceso a mano con las 5 filas y otra (de otro equipo) cronometra; se repite 3 veces y se anota el promedio. La columna «Después» se mide igual: desde el commit del archivo hasta que llega el correo.

| Indicador | Antes (a mano) | Después (automatizado) | Cómo se midió |
|---|---|---|---|
| Tiempo por operación: revisar 5 lecturas y avisar | ⏱ ___ min ___ s (promedio de 3) | Script: 0.1 s por corrida con las 1,666 filas. Del commit al correo: ⏱ ___ min | A mano: cronómetro del celular. Script: `time python flujo/monitor.py alertas --sin-correo` (3 corridas: 0.092, 0.092 y 0.099 s). Del commit al correo: cronómetro |
| Errores: situaciones mal detectadas (alertas que faltan o sobran) con los datos de prueba | ⏱ ___ de 7 | 0 de 7 | Las 7 situaciones sembradas en [6-flujo.md](6-flujo.md#resultado-con-nuestros-datos-de-prueba), comparando lo esperado con lo obtenido |
| Propio del caso: tiempo máximo que un problema pasa sin que el encargado se entere | ≈ 11 h (nadie revisa de 20:00 a 7:00) | ≤ 1 h 30 min (30 min del límite + hasta 1 h para la siguiente corrida); al subir un archivo nuevo, ⏱ ___ min | Horario actual del encargado contra el horario del workflow (`cron: "7 * * * *"`) |

## 2. Pruebas de los requisitos

Las pruebas RF corren solas con cada cambio al código (workflow [Pruebas](.github/workflows/pruebas.yml)); localmente: `python -m unittest discover -s pruebas -v`. Resultado: **10 de 10 pruebas pasan**.

| Prueba | Requisito | Datos de entrada | Esperado | Obtenido | Pasa |
|---|---|---|---|---|---|
| P1 | RF1 | `datos/lecturas.csv` (1,666 filas) | 1,663 lecturas usadas | 1,663 | ✅ |
| P2 | RF1 | `test_rf1_lee_todas_las_lecturas`: 12 filas de S01 y S03 | 12 lecturas | 12 | ✅ |
| P3 | RF2 | `test_rf2_fuera_de_rango_mas_de_30_min_avisa`: S01 a 31 °C de 8:00 a 8:30, vuelve a 25 °C a las 8:40 | 1 alerta de 40 min | 1 alerta de 40 min | ✅ |
| P4 | RF2 | `test_rf2_fuera_de_rango_30_min_o_menos_no_avisa`: S01 a 31 °C de 8:00 a 8:20, vuelve a las 8:30 | Ninguna alerta | Ninguna | ✅ |
| P5 | RF2 | `datos/lecturas.csv` | Alertas de S02, S03 y S05; ninguna de S01 | S02 (50 min), S03 (70 min), S05 (60 min); S01 sin alerta | ✅ |
| P6 | RF3 | `test_rf3_cada_cultivo_tiene_su_rango`: 27.5 °C por 1 h en S01 (jitomate) y S05 (fresa) | Alerta solo en S05 | Solo S05 | ✅ |
| P7 | RF4 | `test_rf4_sensor_que_deja_de_enviar`: S03 manda 2 h, S04 solo 30 min | Alerta de S04 «sigue activa» | Alerta de S04 activa | ✅ |
| P8 | RF4 | `test_rf4_hueco_en_medio_avisa`: S03 de 8:00 a 8:20 y de 9:00 a 9:20 | 1 alerta cerrada | 1 alerta cerrada | ✅ |
| P9 | RF4 | `datos/lecturas.csv` | Alertas de S04 (activa) y S06 (hueco 5 dic) | S04 desde 14:10 activa; S06 de 19:50 a 21:10 | ✅ |
| P10 | RF5 | `test_rf5_datos_con_error_no_detienen_el_proceso`: `ERR`, `-999`, `150`, fecha mala, sensor S77, fila vacía | No falla; ≥ 5 filas reportadas; S77 desconocido | No falla; filas reportadas; S77 detectado | ✅ |
| P11 | RF5 | `test_rf5_formatos_alternos`: `07/12/2026 08:00,s01,"24,5",70` | Fecha leída, sensor S01, 24.5 °C | Igual | ✅ |
| P12 | RF6 | `test_rf6_no_repite_alertas_ya_enviadas` | La alerta ya avisada no vuelve a salir | No vuelve a salir | ✅ |
| P13 | RF6 | Correr dos veces el flujo con el mismo archivo (en Actions) | 2.ª corrida: «nuevas: 0», sin correo | «alertas detectadas: 5 \| nuevas: 0», sin correo ([ejecución](evidencias/README.md)) | ✅ |
| P14 | RF7 | `test_rf7_reporte_diario`: S01 con 20, 25, 30 y 35 °C | mín 20, prom 27.5, máx 35; 75 % en rango | Igual | ✅ |
| P15 | RF7 | `datos/lecturas.csv`, reporte del 6 dic | 6 sensores, S01 con 144 lecturas, 3 alertas del día | 6 sensores, 144 lecturas, 3 alertas | ✅ |
| P16 | RNF1 | Laptop apagada durante 3 horas | 3 ejecuciones con evento `schedule` en Actions | ⏱ pendiente de confirmar en Actions | ⏳ |
| P17 | RNF2 | Buscar en el repositorio el correo del encargado y la contraseña de aplicación | No aparecen | No aparecen: el código solo lee `os.environ` | ✅ |
| P18 | RNF3 | Subir 3 veces un archivo a `datos/` y cronometrar hasta el correo | Menos de 5 min cada vez | ⏱ pendiente de medir | ⏳ |

## 3. Revisión de código

> Autorrevisión hecha antes de la entrega. Como trabajo solo, **falta intercambiar la revisión con otro equipo**: lo que encuentren se corrige y se agrega en una fila nueva con su commit.

| Revisión | Sí / No | Dónde (archivo y línea) | Commit de la corrección |
|---|---|---|---|
| Hay lógica repetida en dos o más lugares | Sí | `flujo/monitor.py`, líneas 317, 323 y 327 (en `e0e2225`): la alerta de «sensor sin datos» se armaba igual en 3 lugares | `8e0e72b` (una sola función `alerta` dentro de `detectar_sin_datos`) |
| Hay archivos o código que no se usan | No | Se revisó cada archivo contra la tabla de [6-flujo.md](6-flujo.md#qué-hay-en-el-repositorio); los `__pycache__` quedan fuera con `.gitignore` | — |
| Las versiones del archivo coinciden con la ficha del stack | Sí | `flujo/.python-version` = 3.12.8, igual que la ficha; acciones `checkout@v4` y `setup-python@v5` iguales | — |
| Hay páginas web, HTML o archivos de interfaz que el proyecto no pide | No | El resultado llega por correo, CSV y Markdown | — |
| Hay contraseñas o datos fijos escritos dentro del código | No | Correo y contraseña vienen de GitHub Secrets; rangos, 30 min y servidor de correo están en `config/` | — |
| Otros defectos encontrados al revisar | Sí | `flujo/monitor.py`, línea 227 (en `e0e2225`): una fila con temperatura `ERR` pero humedad buena no aparecía en el reporte | `578ed70` |
| | Sí | `flujo/monitor.py`, línea 413 (en `e0e2225`): al probar con `--sin-correo` las alertas quedaban marcadas como enviadas y luego no se avisaban | `a5648ef` |
