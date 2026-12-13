# Misión 5. Las herramientas

## 1. Comparación de opciones

Opciones comparadas:

- **A. Python con GitHub Actions** (catálogo): un script de Python que corre en los servidores de GitHub con un horario `cron`.
- **B. Google Apps Script** (catálogo): el archivo de lecturas en Google Drive y un disparador por hora de Apps Script.
- **C. Make** (catálogo): un escenario que cada hora lee el archivo, recorre las filas y manda el correo.

Criterio propio del caso: **analizar una serie de tiempo** (saber cuánto tiempo seguido estuvo fuera de rango un sensor y detectar huecos) sin pagar por cada fila revisada.

| Criterio | Peso | A. Python + GitHub Actions | B. Google Apps Script | C. Make |
|---|---|---|---|---|
| Cumple la restricción del caso (rangos por cultivo y sensor que deja de enviar) | 3 | 5 → 15 | 4 → 12 | 3 → 9 |
| Corre en la nube, sin mi computadora encendida | 3 | 5 → 15 | 5 → 15 | 5 → 15 |
| Tiene el disparador que necesito (cada hora y al subir un archivo) | 3 | 5 → 15 | 4 → 12 | 4 → 12 |
| La sabemos usar o aprender en el tiempo del proyecto | 2 | 4 → 8 | 3 → 6 | 3 → 6 |
| Es gratis o su versión de prueba alcanza | 1 | 5 → 5 | 4 → 4 | 1 → 1 |
| Se puede exportar y guardar en el repositorio | 1 | 5 → 5 | 4 → 4 | 4 → 4 |
| Analizar una serie de tiempo sin pagar por fila (propio) | 2 | 5 → 10 | 3 → 6 | 1 → 2 |
| **Total ponderado** (máximo 75) | | **73** | **59** | **49** |

**Por qué gana A:**

- Las reglas del caso son lógica de tiempos (episodios de más de 30 min, huecos entre lecturas). En Python se escriben y se prueban con pruebas automáticas; en Make serían muchos módulos con iteradores y agregadores.
- El código ya vive en GitHub: no hay que exportar nada después de cada cambio, el repositorio **es** la versión que corre.
- El disparador por archivo es natural: subir `lecturas.csv` a `datos/` es un `push` que dispara el workflow.

**Por qué pierden las otras:**

- **B. Apps Script**: también sirve, pero el disparador «cuando cambia un archivo de Drive» no existe tal cual (habría que revisar cada hora), y el código hay que bajarlo con `clasp` y cuidar que `.clasprc.json` no se suba.
- **C. Make**: con un escenario cada hora y unos 8 módulos por corrida se gastan unos 24 × 30 × 8 ≈ 5,760 créditos al mes, y el plan gratis da 1,000; además el horario mínimo es cada 15 min y la lógica de «más de 30 min seguidos» es difícil de armar con módulos.
- **Zapier** se descartó sin calificar: el plan gratis solo permite flujos de 2 pasos.

## 2. Ficha del stack

| Pieza | Tipo | Versión exacta | Qué hace en mi proyecto | Qué otra opción descarté y por qué |
|---|---|---|---|---|
| Python | Lenguaje de programación | 3.12.8 (fijada en `flujo/.python-version`; se ve en el paso `python --version` del workflow) | Lee el CSV, detecta fuera de rango y sensores sin datos, arma el reporte y manda el correo | JavaScript con Apps Script: obliga a usar Drive y `clasp`; Python es el que mejor dominamos |
| GitHub Actions | Servicio o API | Runner `ubuntu-24.04` | Corre el script cada hora, a las 20:53 y al subir un archivo; guarda el estado con un commit | Make: no alcanzan los créditos gratis (ver matriz) |
| actions/checkout | Servicio o API | v4 | Descarga el repositorio dentro del servidor de Actions | Ninguna: es la acción oficial de GitHub |
| actions/setup-python | Servicio o API | v5 | Instala la versión de Python de `flujo/.python-version` | Usar el Python que trae Ubuntu: su versión cambia sin aviso |
| Librería estándar de Python (`csv`, `json`, `datetime`, `zoneinfo`, `smtplib`, `email`, `unicodedata`, `argparse`, `dataclasses`, `pathlib`) | Librería | La de Python 3.12.8 | Leer CSV, guardar el estado en JSON, manejar fechas y la hora del centro de México (`zoneinfo`, zona `America/Mexico_City`) y enviar el correo | `pandas`: es más pesada que lo que necesita un archivo de unos miles de filas y habría que instalarla en cada corrida |
| `unittest` | Framework | El de Python 3.12.8 | Las 19 pruebas automáticas de los requisitos (`pruebas/test_monitor.py`) | `pytest`: habría que instalarla; `unittest` ya viene con Python |
| Gmail (SMTP) | Servicio o API | `smtp.gmail.com`, puerto 465 (SSL) | Entrega las alertas y el reporte al encargado | Bot de Telegram: el encargado ya usa el correo y el reporte lleva un archivo adjunto |
| GitHub Secrets | Servicio o API | — (función de GitHub) | Guarda el usuario de Gmail, la contraseña de aplicación y el correo del encargado | Escribirlos en el código: prohibido y peligroso |
| CSV | Formato de datos | — | Archivo de los sensores (`datos/`), cultivos y sensores (`config/`), historial de alertas y reporte adjunto | Excel (.xlsx): necesitaría `openpyxl`; los sensores ya exportan CSV |
| JSON | Formato de datos | — | Parámetros (`config/parametros.json`) y alertas ya avisadas (`estado/alertas_enviadas.json`) | Guardar el estado en Google Sheets: otra cuenta y otra credencial más |
| YAML | Formato de datos | — | Los 3 workflows en `.github/workflows/` | Ninguna: es el formato que pide GitHub Actions |
| Markdown y Mermaid | Formato de datos | — | Documentación de las misiones, diagramas y reporte diario en `reportes/` | PDF con `fpdf2`: otra librería que instalar; el reporte en Markdown se lee directo en GitHub y en el correo |

**Archivo de versiones:** [flujo/.python-version](flujo/.python-version) fija Python 3.12.8; [flujo/requirements.txt](flujo/requirements.txt) existe para dejar claro que no hay paquetes externos. Las versiones de las acciones (`@v4`, `@v5`) están en los workflows.

## 3. Decisiones de diseño

| Decisión | Opciones | Elegimos | Consecuencia |
|---|---|---|---|
| Contra qué hora se mide si un sensor «dejó de enviar» (**revisada** después de la revisión del 9 dic) | La lectura más reciente del archivo · La hora real del servidor · La hora real, con una hora inyectable solo para pruebas | **La hora real** en la zona `America/Mexico_City` (se configura en `config/parametros.json`). Para reproducir una prueba con datos de otro día se indica la hora con `--ahora` o con el campo `ahora` al lanzar el workflow a mano | Se detecta el archivo que deja de actualizarse, la caída de todos los sensores y la del último sensor en enviar. La prueba histórica sigue siendo posible, pero ya no define el monitoreo real. La primera versión usaba la lectura más reciente del archivo y no veía esos casos: es el defecto que señaló la revisión |
| Dónde guardar qué alertas ya se avisaron | Nada (avisar en cada corrida) · Google Sheets · Archivo JSON en el repositorio con un commit | JSON en el repositorio | El encargado no recibe el mismo aviso cada hora y el historial queda en `estado/historial_alertas.csv`. El servidor de Actions se borra al terminar, por eso el workflow hace un commit |
| Dónde viven los rangos y el límite de 30 min | Escritos en el código · Archivos en `config/` | Archivos en `config/` | Si el cliente cambia de idea (otro cultivo, otro rango, 20 min en vez de 30) se edita un CSV o un JSON y el `push` vuelve a correr el flujo. No hay que tocar Python |
| Qué día cubre el reporte si GitHub retrasa la ejecución de las 20:53 | El día de la última lectura del archivo · El día en que corre · El día del último corte de las 20:53 | El día del último corte de las 20:53 | Si el reporte corre tarde (ya se vio que GitHub lo retrasa varias horas), sigue saliendo el día correcto. Si ese día no llegaron datos, el reporte lo dice en vez de repetir uno viejo |
| Qué hacer con una fila con error | Detener todo · Saltarla en silencio · Saltarla y reportarla | Saltarla y reportarla | El proceso nunca se cae por un dato malo y el encargado ve en el reporte qué filas no sirvieron. Un valor imposible cuenta como «sin dato» para la regla de sensor caído |
