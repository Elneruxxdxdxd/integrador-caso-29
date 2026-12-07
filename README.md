# Invernaderos Huerta del Altiplano

**Cliente:** Invernadero (caso 29)

**Proceso automatizado:** cada hora se lee el archivo de los sensores de temperatura y humedad; si una lectura sale del rango de su cultivo por más de 30 min, o un sensor deja de enviar datos, se avisa al encargado por correo; cada noche le llega el reporte diario.

**Caso 29:** Manuel García Montes

**Video:** [liga]

| Misión | Archivo |
|---|---|
| 2. El negocio | [2-negocio.md](2-negocio.md) |
| 3. Requisitos | [3-requisitos.md](3-requisitos.md) |
| 4. Los planos | [4-planos.md](4-planos.md) |
| 5. Las herramientas | [5-herramientas.md](5-herramientas.md) |
| 6. Prueba de funcionamiento | [6-flujo.md](6-flujo.md) · carpeta [flujo/](flujo/) |
| 7. Calidad | [7-calidad.md](7-calidad.md) |

**Cómo corre:** GitHub Actions lo dispara cada hora y cada vez que se sube un archivo a [datos/](datos/); el reporte sale solo a las 20:53. Nadie lo toca: el correo y la contraseña viven en GitHub Secrets.

**Carpetas:** [flujo/](flujo/) código · [config/](config/) rangos por cultivo y sensores · [datos/](datos/) archivo de los sensores · [estado/](estado/) y [reportes/](reportes/) los escribe el flujo · [pruebas/](pruebas/) pruebas automáticas · [evidencias/](evidencias/) ejecuciones reales

**Tablero:** [Caso 29 · Invernadero](https://github.com/users/Elneruxxdxdxd/projects/2)
