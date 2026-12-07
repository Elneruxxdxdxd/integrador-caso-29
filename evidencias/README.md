# Evidencias

Ejecuciones reales del flujo en GitHub Actions el 7 de diciembre de 2026, con los datos de prueba de [datos/lecturas.csv](../datos/lecturas.csv) y los tres secretos ya configurados.

| Qué se probó | Ejecución | Resultado en el registro | Commit que dejó el flujo |
|---|---|---|---|
| Vigilar sensores, 1.ª corrida (manual) | [47841180716](https://github.com/Elneruxxdxdxd/integrador-caso-29/actions/runs/47841180716) | `Lecturas: 1663 \| filas con error: 6 \| alertas detectadas: 5 \| nuevas: 5` y `Correo enviado a ***: Invernadero: 5 alerta(s) nueva(s)` | `735dd9f` Alertas enviadas (actualiza [estado/](../estado/)) |
| Reporte diario (manual) | [47842284642](https://github.com/Elneruxxdxdxd/integrador-caso-29/actions/runs/47842284642) | `Correo enviado a ***: Invernadero: reporte diario 2026-12-06` | `e3216ae` Reporte diario ([reportes/](../reportes/)) |
| Vigilar sensores, 2.ª corrida con el mismo archivo (prueba P13) | [47842497104](https://github.com/Elneruxxdxdxd/integrador-caso-29/actions/runs/47842497104) | `alertas detectadas: 5 \| nuevas: 0`, sin correo | Ninguno: no había nada nuevo |

GitHub oculta el correo del encargado con `***` porque viene de un secreto (RNF2).

## Capturas

- `01-actions.png`: la ejecución de Vigilar sensores en verde, en la pestaña Actions.
- `02-correo-alertas.png`: el correo con las 5 alertas en la bandeja del encargado.
- `03-correo-reporte.png`: el correo del reporte diario con el CSV adjunto.
