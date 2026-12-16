# Evidencias

Ejecuciones reales del flujo en GitHub Actions. Los resultados se copiaron de los registros públicos de cada ejecución. GitHub oculta el correo del encargado con `***` porque viene de un secreto (RNF2). Los registros confirman que el script **envió** el correo por SMTP; la recepción en la bandeja se muestra en el video y en las capturas.

## Ejecuciones manuales del 7 de diciembre (versión entregada)

Con los datos de prueba de [datos/lecturas.csv](../datos/lecturas.csv) y los tres secretos ya configurados.

| Qué se probó | Ejecución | Resultado en el registro | Commit que dejó el flujo |
|---|---|---|---|
| Vigilar sensores, 1.ª corrida | [47841180716](https://github.com/Elneruxxdxdxd/integrador-caso-29/actions/runs/47841180716) | Python 3.12.8 · `Lecturas: 1663 \| filas con error: 6 \| alertas detectadas: 5 \| nuevas: 5` y `Correo enviado a ***: Invernadero: 5 alerta(s) nueva(s)` | `735dd9f` Alertas enviadas (actualiza [estado/](../estado/)) |
| Reporte diario | [47842284642](https://github.com/Elneruxxdxdxd/integrador-caso-29/actions/runs/47842284642) | `Correo enviado a ***: Invernadero: reporte diario 2026-12-06` | `e3216ae` Reporte diario ([reportes/](../reportes/)) |
| Vigilar sensores, 2.ª corrida con el mismo archivo (P13) | [47842497104](https://github.com/Elneruxxdxdxd/integrador-caso-29/actions/runs/47842497104) | `alertas detectadas: 5 \| nuevas: 0`, sin correo | Ninguno: no había nada nuevo |

## Ejecuciones programadas del 8 al 12 de diciembre

Todas con el evento `schedule`, en los servidores de GitHub, sin intervención de nadie (RNF1). Hora del centro de México.

| Ejecución | Workflow | Corrió | Observación |
|---|---|---|---|
| [47985376279](https://github.com/Elneruxxdxdxd/integrador-caso-29/actions/runs/47985376279) | Vigilar sensores | 07-dic 22:17 | Éxito |
| [48073123946](https://github.com/Elneruxxdxdxd/integrador-caso-29/actions/runs/48073123946) | Reporte diario | 08-dic 07:42 | Programado 07-dic 20:53: **10 h 49 min tarde**. Reenvió el reporte del 6-dic |
| [48107871916](https://github.com/Elneruxxdxdxd/integrador-caso-29/actions/runs/48107871916) | Vigilar sensores | 08-dic 10:35 | Éxito |
| [48213800260](https://github.com/Elneruxxdxdxd/integrador-caso-29/actions/runs/48213800260) | Vigilar sensores | 08-dic 20:31 | Éxito |
| [48338270700](https://github.com/Elneruxxdxdxd/integrador-caso-29/actions/runs/48338270700) | Reporte diario | 09-dic 09:35 | 12 h 42 min tarde. Reenvió el reporte del 6-dic |
| [48349234408](https://github.com/Elneruxxdxdxd/integrador-caso-29/actions/runs/48349234408) | Vigilar sensores | 09-dic 10:27 | Éxito |
| [48490274763](https://github.com/Elneruxxdxdxd/integrador-caso-29/actions/runs/48490274763) | Vigilar sensores | 10-dic 00:47 | Éxito |
| [48602916365](https://github.com/Elneruxxdxdxd/integrador-caso-29/actions/runs/48602916365) | Reporte diario | 10-dic 11:21 | 14 h 28 min tarde. Reenvió el reporte del 6-dic |
| [48677504711](https://github.com/Elneruxxdxdxd/integrador-caso-29/actions/runs/48677504711) | Vigilar sensores | 10-dic 17:59 | Éxito |
| [48807718276](https://github.com/Elneruxxdxdxd/integrador-caso-29/actions/runs/48807718276) | Vigilar sensores | 11-dic 08:55 | Éxito |
| [48850471118](https://github.com/Elneruxxdxdxd/integrador-caso-29/actions/runs/48850471118) | Reporte diario | 11-dic 12:43 | 15 h 50 min tarde. Reenvió el reporte del 6-dic |
| [48948088913](https://github.com/Elneruxxdxdxd/integrador-caso-29/actions/runs/48948088913) | Vigilar sensores | 12-dic 01:39 | Éxito |
| [49003636371](https://github.com/Elneruxxdxdxd/integrador-caso-29/actions/runs/49003636371) | Reporte diario | 12-dic 11:25 | 14 h 32 min tarde. Reenvió el reporte del 6-dic |
| [49043118631](https://github.com/Elneruxxdxdxd/integrador-caso-29/actions/runs/49043118631) | Vigilar sensores | 12-dic 17:59 | `alertas detectadas: 5 \| nuevas: 0`: no vio que el archivo llevaba 6 días sin cambiar |

**Lo que muestran:**

1. **El defecto de la revisión ocurrió en la nube.** Con el archivo sin cambios desde el 6 de diciembre, las revisiones de los días 8 a 12 siguieron diciendo `nuevas: 0` (no detectaron sensores sin datos) y los reportes repitieron el del 6 de diciembre. La versión corregida mide contra la hora real y reporta el día del corte (ver [6-flujo.md](../6-flujo.md#escenarios-de-la-corrección-del-reloj)).
2. **GitHub no respeta el horario exacto.** En vez de unas 115 ejecuciones horarias hubo 9, y el reporte salió entre 10 y 16 horas tarde. Se documenta en [6-flujo.md](../6-flujo.md#límites-conocidos).

## Ejecuciones de la versión corregida

Disparadas por el `push` de la corrección (commit `906e731`) el 12 de diciembre a las 23:06, hora del centro de México.

| Qué se probó | Ejecución | Resultado en el registro | Commit que dejó el flujo |
|---|---|---|---|
| Pruebas automáticas | [49069930528](https://github.com/Elneruxxdxdxd/integrador-caso-29/actions/runs/49069930528) | Python 3.12.8 · `Ran 19 tests` · `OK` | — |
| Vigilar sensores con la hora real (mismo archivo, congelado desde el 6 dic 23:50) | [49069930564](https://github.com/Elneruxxdxdxd/integrador-caso-29/actions/runs/49069930564) | `Hora de referencia: 2026-12-12 23:06 (reloj real, America/Mexico_City)` · `alertas detectadas: 10 \| nuevas: 5` · `Correo enviado a ***: Invernadero: 5 alerta(s) nueva(s)`. Las 5 nuevas son S01, S02, S03, S05 y S06 sin datos desde el 6 dic 23:50; S04 ya se había avisado | `7d647c8` Alertas enviadas |

Con el mismo archivo, la versión anterior decía `nuevas: 0` (ejecución 49043118631, arriba). El primer *Reporte diario* programado después de la corrección está en la sección siguiente.

## Ejecución del video (16 de diciembre)

Grabada en el [video](https://youtu.be/IzjglmULYsc). Disparo: se subió `datos/lecturas-video.csv` (commit `41841a2`) a las 08:35, hora del centro de México.

| Qué se probó | Ejecución | Resultado en el registro | Commit que dejó el flujo |
|---|---|---|---|
| Vigilar sensores, disparada por el `push` del archivo | [49821475134](https://github.com/Elneruxxdxdxd/integrador-caso-29/actions/runs/49821475134) | `Hora de referencia: 2026-12-16 08:35 (reloj real, America/Mexico_City)` · `Lecturas: 1770 \| filas con error: 9 \| alertas detectadas: 18 \| nuevas: 8` · `Correo enviado a ***: Invernadero: 8 alerta(s) nueva(s)` | `056cf6b` Alertas enviadas |
| Vigilar sensores, segunda corrida con los mismos datos | [49821886081](https://github.com/Elneruxxdxdxd/integrador-caso-29/actions/runs/49821886081) | `alertas detectadas: 18 \| nuevas: 0`, sin correo (no repite avisos) | Ninguno |
| Reporte diario programado (versión corregida) | [49811274480](https://github.com/Elneruxxdxdxd/integrador-caso-29/actions/runs/49811274480) | Corrió a las 07:45 del 16 dic (programado 15 dic 20:53) y reportó el **15 de diciembre**, el día del corte, no el 6 de diciembre como la versión anterior: `Invernadero: reporte diario 2026-12-15` | Reporte diario |

## Capturas por agregar

Guardar en esta carpeta con estos nombres:

- `01-actions.png`: la pestaña Actions con las ejecuciones en verde.
- `02-correo-alertas.png`: el correo de alertas en la bandeja del encargado.
- `03-correo-reporte.png`: el correo del reporte diario con el CSV adjunto.
