# Misión 2. El negocio

**Cliente:** Invernaderos Huerta del Altiplano (empresa inventada). Tiene 3 naves con 5 cultivos: jitomate, pepino, pimiento, fresa y lechuga. Cada nave tiene sensores que miden temperatura y humedad cada 10 minutos y los guardan en un archivo CSV.

**Problema actual:** el encargado revisa a mano el archivo (o la pantalla de cada sensor) varias veces al día, compara cada valor con la tabla de rangos de su cultivo y, si algo está mal, abre o cierra ventilas, riega o enciende la calefacción. Si se distrae o es de noche, una helada o un golpe de calor de una hora puede dañar la cosecha. Además, si un sensor se queda sin batería nadie lo nota hasta que alguien pasa por la nave.

## Lienzo del modelo de negocio

| Socios clave | Actividades clave | Propuesta de valor | Relación con clientes | Segmentos de clientes |
|---|---|---|---|---|
| Proveedor de semilla y plántula<br>Proveedor de sensores y su mantenimiento<br>Proveedor de fertilizantes<br>Transportista refrigerado | Sembrar, cuidar y cosechar<br>**Mantener el clima de cada nave dentro del rango del cultivo**<br>Empacar y entregar | Hortalizas y fresa frescas, del mismo tamaño y calidad todo el año, gracias a un clima controlado | Pedidos fijos por semana con los mismos compradores<br>Atención por WhatsApp y teléfono | Supermercados y tiendas de la región<br>Centrales de abasto (San Luis Potosí, Monterrey)<br>Restaurantes locales |
| | **Recursos clave** | | **Canales** | |
| | 3 naves de invernadero<br>6 sensores de temperatura y humedad<br>Encargado de producción y 8 trabajadores<br>Sistema de riego y ventilas | | Venta directa a compradores<br>Entrega en su propio camión o con transportista | |

| Estructura de costos | Fuentes de ingreso |
|---|---|
| Mano de obra (la más alta)<br>Agua, luz y gas de calefacción<br>Semilla, fertilizante y empaque<br>Mantenimiento de naves y sensores<br>**Pérdidas por cosecha dañada por clima** | Venta por caja o por kilo de jitomate, pepino, pimiento, fresa y lechuga<br>Contratos semanales con supermercados |

## Valor de la automatización

La automatización no cambia lo que vende el invernadero: protege su actividad clave (el clima de cada nave) y reduce dos costos: horas del encargado y cosecha perdida.

## Ahorro estimado

> **Son estimaciones, no mediciones.** Los minutos por revisión, el número de revisiones al día y el sueldo son supuestos razonables para un cliente inventado. El tiempo real de la revisión a mano se cronometra en la [Misión 7](7-calidad.md#1-indicadores-antes-y-después).

| Concepto | Hoy (a mano) | Con la automatización |
|---|---|---|
| Revisar los 6 sensores y comparar con la tabla de rangos | 10 min por revisión × 12 revisiones al día (cada hora del turno) = 120 min/día | 0 min: lo hace el flujo cada hora, también de noche |
| Armar el reporte diario | 30 min/día | 0 min: llega solo por correo a las 20:53 |
| **Total estimado por semana** (7 días) | (120 + 30) × 7 = **1,050 min ≈ 17.5 h** | ≈ 0 h de revisión; el encargado solo lee los avisos |

**Ahorro estimado en dinero:** suponiendo un sueldo de encargado de $70 por hora, 17.5 h × $70 ≈ **$1,225 por semana** (≈ $4,900 al mes).

**Ahorro que no se ve en la tabla:** hoy entre las 20:00 y las 7:00 nadie revisa. Una helada de 2 horas en la nave de pepino puede perder una parte de la cosecha de la semana. Con el flujo, el aviso también sale de noche. El tiempo hasta el aviso tiene dos partes: los 30 min que exige el caso antes de alertar, más la espera hasta la siguiente revisión (hasta 1 h con la revisión horaria). En el peor caso son alrededor de 1 h 30 min, y puede ser más si GitHub retrasa la ejecución programada (ver [6-flujo.md](6-flujo.md#límites-conocidos)). Cuando se sube un archivo nuevo, la revisión corre en ese momento.
