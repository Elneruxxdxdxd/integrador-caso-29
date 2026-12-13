# Invernaderos Huerta del Altiplano · Caso 29

**Proceso automatizado:** cada hora se revisa el archivo de los sensores de temperatura y humedad. Si una lectura sale del rango de su cultivo por más de 30 min, o un sensor pasa más de 30 min sin enviar un dato útil (medido contra la hora real), se avisa al encargado por correo. Cada noche le llega el reporte del día.

**Equipo:** Manuel García Montes (24660395), trabajo individual · Fundamentos de Ingeniería de Software (SCC-1007)

**Video (2 min):** pendiente de subir. El guion está en [6-flujo.md](6-flujo.md#video).

| Misión | Archivo |
|---|---|
| 2. El negocio | [2-negocio.md](2-negocio.md) |
| 3. Requisitos | [3-requisitos.md](3-requisitos.md) |
| 4. Los planos | [4-planos.md](4-planos.md) |
| 5. Las herramientas | [5-herramientas.md](5-herramientas.md) |
| 6. Prueba de funcionamiento | [6-flujo.md](6-flujo.md) · código en [flujo/](flujo/) |
| 7. Calidad | [7-calidad.md](7-calidad.md) |
| Evidencias | [evidencias/](evidencias/README.md): ejecuciones reales en GitHub Actions |

**Cómo corre:** GitHub Actions dispara la revisión cada hora (minuto 7) y cada vez que se sube un archivo a [datos/](datos/); el reporte se programa a las 20:53, hora del centro de México. Nadie tiene que tocar nada: el correo y la contraseña viven en GitHub Secrets.

**Carpetas:** [flujo/](flujo/) código · [config/](config/) rangos por cultivo, sensores y parámetros · [datos/](datos/) archivo de los sensores · [estado/](estado/) y [reportes/](reportes/) los escribe el flujo · [pruebas/](pruebas/) pruebas automáticas · [evidencias/](evidencias/) ejecuciones reales

**Gestión:** [tablero del proyecto](https://github.com/users/Elneruxxdxdxd/projects/2) · [issues por misión](https://github.com/Elneruxxdxdxd/integrador-caso-29/issues?q=is%3Aissue) con los hitos Revisión 1, Revisión 2 y Entrega
