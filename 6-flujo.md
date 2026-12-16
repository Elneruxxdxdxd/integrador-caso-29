# Misión 6. Prueba de funcionamiento

## Diagrama del flujo de alertas (cada hora)

Workflow: [.github/workflows/vigilar-sensores.yml](.github/workflows/vigilar-sensores.yml) · Código: [flujo/monitor.py](flujo/monitor.py), función `tarea_alertas`.

```mermaid
flowchart TD
    A1{{"A1 Disparo<br/>cada hora (minuto 7)<br/>o al subir un archivo a datos/"}}
    A2["A2 Cargar configuración y hora de referencia<br/>cultivos.csv · sensores.csv · parametros.json<br/>hora real del centro de México (o --ahora en pruebas)"]
    A3["A3 Leer y validar lecturas<br/>todos los CSV de datos/"]
    E1[/"Fila con error:<br/>se aparta y se anota"/]
    A4["A4 Detectar fuera de rango<br/>por sensor, variable y cultivo"]
    D1{"¿Más de 30 min<br/>fuera del rango<br/>de su cultivo?"}
    A5["A5 Detectar sensores sin datos<br/>última lectura útil de cada sensor<br/>contra la hora de referencia"]
    D2{"¿Más de 30 min<br/>sin un dato útil?<br/>(incluye archivo congelado<br/>o vacío)"}
    A6["A6 Quitar alertas ya avisadas<br/>(estado/alertas_enviadas.json)"]
    D3{"¿Hay alertas<br/>nuevas?"}
    A7["A7 Enviar correo al encargado"]
    A8["A8 Guardar estado y historial<br/>con un commit"]
    FIN(["Fin"])

    A1 --> A2 --> A3
    A3 -. "dato vacío, ERR, -999,<br/>fecha ilegible, sensor desconocido" .-> E1
    A3 --> A4 --> D1
    D1 -- "Sí" --> ALR1["Alerta fuera de rango"]
    D1 -- "No" --> A5
    ALR1 --> A5
    A5 --> D2
    D2 -- "Sí" --> ALR2["Alerta sin datos"]
    D2 -- "No" --> A6
    ALR2 --> A6
    A6 --> D3
    D3 -- "No" --> FIN
    D3 -- "Sí" --> A7 --> A8 --> FIN
```

## Diagrama del reporte diario (20:53)

Workflow: [.github/workflows/reporte-diario.yml](.github/workflows/reporte-diario.yml) · Código: función `tarea_reporte`.

```mermaid
flowchart TD
    R1{{"R1 Disparo<br/>20:53 hora del centro de México"}}
    R2["R2 Elegir el día del último corte de las 20:53<br/>leer lecturas y alertas (pasos A2 a A5)<br/>y resumir ese día por sensor"]
    D4{"¿Llegaron lecturas<br/>ese día?"}
    R2b["Anotar en el reporte:<br/>no llegó ninguna lectura útil"]
    R3["R3 Guardar reportes/reporte-AAAA-MM-DD.md y .csv"]
    R4["R4 Enviar correo al encargado<br/>con el CSV adjunto"]
    R5["R5 Commit del reporte"]
    R1 --> R2 --> D4
    D4 -- "Sí" --> R3
    D4 -- "No" --> R2b --> R3
    R3 --> R4 --> R5
```

## Qué hay en el repositorio

| Archivo o carpeta | Para qué sirve |
|---|---|
| `flujo/monitor.py` | El flujo completo (lectura, detección, correo, reporte) |
| `flujo/.python-version` | Versión de Python que instala el workflow |
| `flujo/requirements.txt` | Indica que no hay paquetes externos |
| `.github/workflows/vigilar-sensores.yml` | Disparo cada hora y al subir datos |
| `.github/workflows/reporte-diario.yml` | Disparo del reporte diario |
| `.github/workflows/pruebas.yml` | Corre las pruebas con cada cambio al código |
| `config/cultivos.csv` | Rangos de temperatura y humedad de cada cultivo |
| `config/sensores.csv` | Qué sensor está en qué nave y con qué cultivo |
| `config/parametros.json` | Los 30 min, la zona horaria, la hora del reporte, los valores imposibles y el servidor de correo |
| `datos/` | Aquí se sube el archivo de los sensores |
| `estado/` | Lo escribe el flujo: alertas ya avisadas e historial |
| `reportes/` | Lo escribe el flujo: un reporte por día |
| `pruebas/test_monitor.py` | Pruebas automáticas de los requisitos |
| `evidencias/` | Ejecuciones reales en Actions (ligas y resultados de los registros) |

## Configuración (una sola vez)

1. En la cuenta de Gmail que enviará los avisos, activar la verificación en 2 pasos y crear una **contraseña de aplicación** (Cuenta de Google → Seguridad → Contraseñas de aplicaciones).
2. En el repositorio: **Settings → Secrets and variables → Actions → New repository secret**, crear:
   - `SMTP_USUARIO`: el correo de Gmail que envía.
   - `SMTP_CLAVE`: la contraseña de aplicación de 16 letras.
   - `CORREO_ENCARGADO`: el correo que recibe los avisos.
3. En **Settings → Actions → General → Workflow permissions**, elegir **Read and write permissions** (para que el flujo pueda guardar `estado/` y `reportes/`).

## Cómo se hace la prueba con los datos del docente

1. Reemplazar `datos/lecturas.csv` por el archivo del docente (en GitHub: abrir `datos/` → **Add file → Upload files**, o borrar el archivo de ejemplo y subir el nuevo) y hacer **Commit**.
2. No se toca nada más: el `push` dispara **Vigilar sensores**; en unos 2 minutos llega el correo de alertas. Esta corrida usa la **hora real**: si el archivo trae datos de días pasados, además de las lecturas fuera de rango avisará que los sensores llevan tiempo sin enviar, que es lo correcto en operación.
3. Para ver el resultado tal como habría sido en el momento de los datos: **Actions → Vigilar sensores → Run workflow** y escribir en `ahora` la hora de la última lectura del archivo (por ejemplo `2026-12-06 23:50`). Las alertas que ya se avisaron no se repiten.
4. Para el reporte: **Actions → Reporte diario → Run workflow** con `fecha` = el día de los datos (o esperar a las 20:53 para el reporte del día en curso).

El flujo acepta columnas con otros nombres (`fecha`, `timestamp`, `sensor`, `temp`, `hum`, `hr`...), separador `,` o `;`, coma decimal y fechas `AAAA-MM-DD HH:MM` o `DD/MM/AAAA HH:MM`. Si el archivo del docente trae una columna `cultivo`, se usa aunque el sensor no esté en `config/sensores.csv`; si trae sensores nuevos sin cultivo, se avisan como «sin cultivo asignado» y basta con agregarlos a `config/sensores.csv`.

## Resultado con nuestros datos de prueba

Archivo [datos/lecturas.csv](datos/lecturas.csv): 6 sensores, 5 y 6 de diciembre, una lectura cada 10 min, con 6 situaciones sembradas a propósito y 7 filas con errores. Comando: `python flujo/monitor.py alertas --sin-correo --ahora "2026-12-06 23:50"` (hora de la última lectura del archivo). Resultado: `alertas detectadas: 5`, las mismas claves que ya se habían avisado el 7 de diciembre, por eso la corrección no repite correos.

| Situación sembrada | Resultado esperado | Resultado obtenido |
|---|---|---|
| S02 (jitomate) humedad > 85 % de 13:00 a 13:40 del 5 dic | Alerta (50 min) | ✅ Alerta 13:00–13:50 (50 min) |
| S01 (jitomate) 31.5 °C de 15:00 a 15:10 del 5 dic | Sin alerta (20 min) | ✅ Sin alerta |
| S06 (lechuga) sin lecturas de 20:00 a 21:00 del 5 dic | Alerta sensor sin datos | ✅ Alerta 19:50–21:10 |
| S03 (pepino) 16.2 °C de 03:00 a 04:00 del 6 dic | Alerta (70 min) | ✅ Alerta 03:00–04:10 (1 h 10 min) |
| S05 (fresa) 27.5–29 °C de 12:00 a 12:50 del 6 dic, mientras S06 (lechuga) estaba a 23.5 °C | Alerta solo en fresa | ✅ Alerta solo S05 (60 min) |
| S04 (pepino) deja de enviar desde las 14:20 del 6 dic | Alerta «sigue activa» | ✅ Alerta desde 14:10 |
| `ERR`, `-999`, `150 %`, valores vacíos, fecha `2026-13-45`, sensor `S99`, fila repetida, coma decimal | El proceso no se cae y reporta las filas | ✅ 1,663 lecturas usadas, 6 filas reportadas |

## Escenarios de la corrección del reloj

Cubiertos por las pruebas automáticas de la clase `PruebasRelojReal` en [pruebas/test_monitor.py](pruebas/test_monitor.py) y por corridas del script con el archivo de ejemplo.

| Escenario | Hora de referencia | Resultado esperado | Resultado obtenido |
|---|---|---|---|
| Los 6 sensores mandan hasta las 12:00 y el archivo ya no cambia (caso señalado en la revisión) | 13:07 | 6 alertas «sigue activa» de 67 min | ✅ 6 alertas de 67 min |
| Cae solo S04 a las 12:00; los demás siguen hasta las 13:00 | 13:07 | Solo S04 (67 min) | ✅ Solo S04 |
| S06 es el último en enviar (12:10) y luego se calla con el archivo | 12:45 | Alerta de S06 (35 min) | ✅ S06, 35 min |
| Última lectura a las 12:00 | 12:30 (30 min exactos) | Ninguna alerta: el límite es «más de 30 min» | ✅ Ninguna |
| Archivo vacío (solo encabezado) | 13:07 | 6 alertas «sigue activa» | ✅ 6 alertas |
| Todas las lecturas inválidas (`ERR`, vacíos) | 13:07 | 6 alertas «sigue activa» | ✅ 6 alertas |
| Prueba histórica: hay lecturas hasta las 15:00 pero se indica `--ahora` 12:00 | 12:00 | Ninguna alerta: lo posterior aún no había llegado | ✅ Ninguna |
| Archivo de ejemplo (último dato: 6 dic 23:50) con la hora real | 8 dic 21:00 | 5 alertas nuevas: S01, S02, S03, S05 y S06 sin datos desde el 6 dic 23:50 (S04 ya se había avisado) | ✅ `alertas detectadas: 10 \| nuevas: 5` |
| Reporte sin `--fecha` cuando no llegaron datos ese día | 9 dic 21:00 | Reporte del 9 dic con 0 lecturas y la nota «No llegó ninguna lectura útil» | ✅ `reporte-2026-12-09.md` con la nota |
| Reporte de las 20:53 que GitHub retrasa hasta la mañana | 8 dic 07:42 | Reporte del 7 dic, no del 8 | ✅ `reporte diario 2026-12-07` |

## Límites conocidos

- **Retrasos del horario de GitHub.** GitHub puede retrasar u omitir ejecuciones programadas (`schedule`) cuando sus servidores están cargados. En este repositorio, de la noche del 7 al 12 de diciembre, *Vigilar sensores* corrió por horario 9 veces en lugar de unas 115, y *Reporte diario* salió entre 10 h 49 min y 15 h 50 min después de las 20:53 (ver [evidencias](evidencias/README.md#ejecuciones-programadas-del-8-al-12-de-diciembre)). Por eso: (1) el disparo por `push` revisa en el momento en que se sube un archivo nuevo, sin depender del horario; (2) el reporte toma el día del último corte de las 20:53, así que aunque salga tarde es del día correcto; (3) el tiempo hasta el aviso por horario no se puede garantizar en 1 h 30 min. Una mejora posible es disparar el workflow desde un servicio externo de cron con la API de GitHub, a cambio de otra herramienta y otro token.
- **Porcentaje en rango.** El reporte cuenta el porcentaje de **lecturas** en rango. Como las lecturas llegan cada 10 min es una buena aproximación del tiempo en rango, pero no es lo mismo si hay huecos sin datos.
- **Fallos de envío o de guardado.** Si Gmail rechaza el correo, el script termina con error, la ejecución queda en rojo (GitHub avisa al dueño del repositorio por correo) y el estado **no** se guarda, así que la siguiente corrida reintenta las mismas alertas. Si falla el commit del estado después de enviar, la siguiente corrida puede repetir ese aviso una vez: se prefiere un aviso repetido a uno perdido.
- **Archivo vacío.** Si el archivo no trae ningún dato útil no se sabe desde cuándo faltan; la alerta se fecha desde el inicio del día y se repite como máximo una vez al día mientras siga así.

## Video

**Liga:** [https://youtu.be/IzjglmULYsc](https://youtu.be/IzjglmULYsc) · grabado el 16 de diciembre de 2026. La ejecución que aparece en el video está en [evidencias](evidencias/README.md#ejecución-del-video-16-de-diciembre).

Guion de 2 minutos, sin tocar nada después del disparo:

| Tiempo | Qué se muestra |
|---|---|
| 0:00–0:15 | El repositorio y `config/cultivos.csv`: cada cultivo tiene su rango |
| 0:15–0:35 | **Disparo:** se sube un archivo nuevo a `datos/` (Add file → Upload files → Commit). A partir de aquí no se toca nada |
| 0:35–1:05 | Pestaña Actions: *Vigilar sensores* arranca solo por el `push`, se abre el registro y se ve `Hora de referencia`, `Lecturas` y `alertas detectadas` |
| 1:05–1:30 | **Resultado:** el correo de alertas en la bandeja del encargado (fuera de rango y sensores sin datos) y el commit automático en `estado/` |
| 1:30–2:00 | **Reporte:** el correo del reporte diario con el CSV adjunto y el archivo en `reportes/` |
