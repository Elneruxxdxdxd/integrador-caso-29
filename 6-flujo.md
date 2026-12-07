# Misión 6. Prueba de funcionamiento

## Diagrama del flujo de alertas (cada hora)

Workflow: [.github/workflows/vigilar-sensores.yml](.github/workflows/vigilar-sensores.yml) · Código: [flujo/monitor.py](flujo/monitor.py), función `tarea_alertas`.

```mermaid
flowchart TD
    A1{{"A1 Disparo<br/>cada hora (minuto 7)<br/>o al subir un archivo a datos/"}}
    A2["A2 Cargar configuración<br/>cultivos.csv · sensores.csv · parametros.json"]
    A3["A3 Leer y validar lecturas<br/>todos los CSV de datos/"]
    E1[/"Fila con error:<br/>se aparta y se anota"/]
    A4["A4 Detectar fuera de rango<br/>por sensor, variable y cultivo"]
    D1{"¿Más de 30 min<br/>fuera del rango<br/>de su cultivo?"}
    A5["A5 Detectar sensores sin datos"]
    D2{"¿Más de 30 min<br/>sin un dato útil?"}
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
    R2["R2 Leer lecturas y alertas (pasos A2 a A5)<br/>y resumir el día por sensor"]
    R3["R3 Guardar reportes/reporte-AAAA-MM-DD.md y .csv"]
    R4["R4 Enviar correo al encargado<br/>con el CSV adjunto"]
    R5["R5 Commit del reporte"]
    R1 --> R2 --> R3 --> R4 --> R5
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
| `config/parametros.json` | Los 30 min, los valores imposibles y el servidor de correo |
| `datos/` | Aquí se sube el archivo de los sensores |
| `estado/` | Lo escribe el flujo: alertas ya avisadas e historial |
| `reportes/` | Lo escribe el flujo: un reporte por día |
| `pruebas/test_monitor.py` | Pruebas automáticas de los requisitos |
| `evidencias/` | Ejecuciones reales en Actions y capturas de los correos |

## Configuración (una sola vez)

1. En la cuenta de Gmail que enviará los avisos, activar la verificación en 2 pasos y crear una **contraseña de aplicación** (Cuenta de Google → Seguridad → Contraseñas de aplicaciones).
2. En el repositorio: **Settings → Secrets and variables → Actions → New repository secret**, crear:
   - `SMTP_USUARIO`: el correo de Gmail que envía.
   - `SMTP_CLAVE`: la contraseña de aplicación de 16 letras.
   - `CORREO_ENCARGADO`: el correo que recibe los avisos.
3. En **Settings → Actions → General → Workflow permissions**, elegir **Read and write permissions** (para que el flujo pueda guardar `estado/` y `reportes/`).

## Cómo se hace la prueba con los datos del docente

1. Reemplazar `datos/lecturas.csv` por el archivo del docente (en GitHub: abrir `datos/` → **Add file → Upload files**, o borrar el archivo de ejemplo y subir el nuevo) y hacer **Commit**.
2. No se toca nada más: el `push` dispara **Vigilar sensores**; en unos 2 minutos llega el correo de alertas.
3. Para el reporte: pestaña **Actions → Reporte diario → Run workflow** (o esperar a las 20:53).

El flujo acepta columnas con otros nombres (`fecha`, `timestamp`, `sensor`, `temp`, `hum`, `hr`...), separador `,` o `;`, coma decimal y fechas `AAAA-MM-DD HH:MM` o `DD/MM/AAAA HH:MM`. Si el archivo del docente trae una columna `cultivo`, se usa aunque el sensor no esté en `config/sensores.csv`; si trae sensores nuevos sin cultivo, se avisan como «sin cultivo asignado» y basta con agregarlos a `config/sensores.csv`.

## Resultado con nuestros datos de prueba

Archivo [datos/lecturas.csv](datos/lecturas.csv): 6 sensores, 5 y 6 de diciembre, una lectura cada 10 min, con 5 situaciones sembradas a propósito y 7 filas con errores.

| Situación sembrada | Resultado esperado | Resultado obtenido |
|---|---|---|
| S02 (jitomate) humedad > 85 % de 13:00 a 13:40 del 5 dic | Alerta (50 min) | ✅ Alerta 13:00–13:50 (50 min) |
| S01 (jitomate) 31.5 °C de 15:00 a 15:10 del 5 dic | Sin alerta (20 min) | ✅ Sin alerta |
| S06 (lechuga) sin lecturas de 20:00 a 21:00 del 5 dic | Alerta sensor sin datos | ✅ Alerta 19:50–21:10 |
| S03 (pepino) 16.2 °C de 03:00 a 04:00 del 6 dic | Alerta (70 min) | ✅ Alerta 03:00–04:10 |
| S05 (fresa) 27.5–29 °C de 12:00 a 12:50 del 6 dic, mientras S06 (lechuga) estaba a 23.5 °C | Alerta solo en fresa | ✅ Alerta solo S05 (60 min) |
| S04 (pepino) deja de enviar desde las 14:20 del 6 dic | Alerta «sigue activa» | ✅ Alerta desde 14:10 |
| `ERR`, `-999`, `150 %`, valores vacíos, fecha `2026-13-45`, sensor `S99`, fila repetida, coma decimal | El proceso no se cae y reporta las filas | ✅ 1,663 lecturas usadas, 6 filas reportadas |

## Video

[liga al video de 2 minutos]: se muestra la subida del archivo, nadie toca nada, y se enseñan la ejecución en Actions, el correo de alertas y el reporte.
