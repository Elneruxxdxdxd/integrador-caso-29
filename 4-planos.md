# Misión 4. Los planos

## Diagrama de casos de uso

Actores: el **encargado** del invernadero (persona), los **sensores** que suben su archivo de lecturas (sistema externo), el **reloj de GitHub Actions** que dispara el flujo (sistema externo) y **Gmail**, que entrega los correos (sistema externo).

```mermaid
flowchart LR
    encargado(["👤 Encargado"])
    sensores(["🌡️ Sensores<br/>(suben lecturas.csv)"])
    reloj(["⏰ Reloj de<br/>GitHub Actions"])
    gmail(["✉️ Gmail"])

    subgraph sistema["Monitor del invernadero"]
        cu1(("CU1 Recibir archivo<br/>de lecturas"))
        cu2(("CU2 Revisar<br/>lecturas"))
        cu3(("CU3 Avisar lectura<br/>fuera de rango"))
        cu4(("CU4 Avisar sensor<br/>sin datos"))
        cu5(("CU5 Enviar<br/>reporte diario"))
        cu6(("CU6 Configurar rangos<br/>por cultivo"))
    end

    sensores --> cu1
    cu1 -. "«include»" .-> cu2
    reloj --> cu2
    reloj --> cu5
    cu2 -. "«include»" .-> cu3
    cu2 -. "«include»" .-> cu4
    cu3 --> gmail
    cu4 --> gmail
    cu5 --> gmail
    gmail --> encargado
    encargado --> cu6
```

| Caso de uso | Actor que lo inicia | Qué hace el sistema |
|---|---|---|
| CU1 Recibir archivo de lecturas | Sensores | Al subirse un archivo nuevo a `datos/`, dispara la revisión al momento |
| CU2 Revisar lecturas | Reloj (cada hora) o CU1 | Lee todas las lecturas, aparta las filas con errores y busca problemas |
| CU3 Avisar lectura fuera de rango | CU2 | Si una variable pasa más de 30 min fuera del rango de su cultivo, manda correo al encargado (una sola vez) |
| CU4 Avisar sensor sin datos | CU2 | Si un sensor pasa más de 30 min sin un dato útil, manda correo al encargado (una sola vez) |
| CU5 Enviar reporte diario | Reloj (20:53) | Resume el día por sensor, lo guarda en `reportes/` y lo manda por correo con un CSV adjunto |
| CU6 Configurar rangos por cultivo | Encargado | Cambia rangos, cultivos, sensores o los 30 min en `config/` sin tocar el código |

## Diagrama de clases

Las clases están en [flujo/monitor.py](flujo/monitor.py). `Monitor` no es una clase en el código: es el módulo con las funciones que ejecutan el flujo; se dibuja aquí para mostrar qué usa a qué.

```mermaid
classDiagram
    class Cultivo {
        +nombre: str
        +rangos: dict
        +en_rango(variable, valor) bool
    }
    class Sensor {
        +sensor_id: str
        +nave: str
        +cultivo: Cultivo
    }
    class Lectura {
        +fecha_hora: datetime
        +sensor_id: str
        +valores: dict
    }
    class Alerta {
        +tipo: str
        +sensor_id: str
        +nave: str
        +cultivo: str
        +variable: str
        +inicio: datetime
        +fin: datetime
        +detalle: str
        +sigue_activa: bool
        +clave() str
        +minutos() int
        +texto() str
    }
    class ResultadoLectura {
        +lecturas: list~Lectura~
        +filas_con_error: list
        +sensores_desconocidos: set
    }
    class Monitor {
        <<módulo>>
        +leer_lecturas() ResultadoLectura
        +detectar_fuera_de_rango() list~Alerta~
        +detectar_sin_datos() list~Alerta~
        +alertas_nuevas(alertas, estado) list~Alerta~
        +enviar_correo(asunto, cuerpo, adjuntos)
        +guardar_estado(estado, nuevas)
        +resumen_del_dia(dia) list
        +tarea_alertas()
        +tarea_reporte(fecha)
    }

    Sensor "*" --> "1" Cultivo : se compara con
    Lectura "*" --> "1" Sensor : la manda
    ResultadoLectura "1" o-- "*" Lectura
    Monitor ..> ResultadoLectura : crea
    Monitor ..> Alerta : crea
    Alerta "*" --> "1" Sensor : sobre
```

## Tabla de trazabilidad

Pasos del flujo numerados como en [6-flujo.md](6-flujo.md): **A1–A8** flujo de alertas, **R1–R5** flujo del reporte.

| Requisito | Caso de uso | Clase | Paso del flujo |
|---|---|---|---|
| RF1 Leer las lecturas cada hora | CU1, CU2 | Lectura, ResultadoLectura, Monitor | A1 Disparo · A3 Leer y validar lecturas |
| RF2 Avisar fuera de rango > 30 min | CU3 | Alerta, Monitor | A4 Detectar fuera de rango · A7 Enviar correo |
| RF3 Rangos por cultivo (restricción) | CU3, CU6 | Cultivo, Sensor | A2 Cargar configuración · A4 Detectar fuera de rango |
| RF4 Avisar sensor sin datos (restricción) | CU4 | Alerta, Sensor, Monitor | A5 Detectar sensores sin datos · A7 Enviar correo |
| RF5 Tolerar datos con errores | CU2 | ResultadoLectura | A3 Leer y validar lecturas |
| RF6 No repetir alertas | CU3, CU4 | Alerta (clave), Monitor | A6 Quitar alertas ya avisadas · A8 Guardar estado |
| RF7 Reporte diario | CU5 | Monitor, Sensor, Lectura | R1–R5 |
| RNF1 Corre en la nube | CU2, CU5 | Monitor | A1 y R1 (workflows de GitHub Actions) |
| RNF2 Secretos fuera del código | CU3, CU4, CU5 | Monitor (`enviar_correo`) | A7 y R4 (lee GitHub Secrets) |
| RNF3 Alerta en menos de 5 min | CU1 | Monitor | A1 (disparo por `push`) a A7 |

**Comprobación:** los 10 requisitos tienen caso de uso, clase y paso; las 6 clases aparecen en al menos un requisito (Cultivo → RF3; Sensor → RF3, RF4, RF7; Lectura → RF1, RF7; Alerta → RF2, RF4, RF6; ResultadoLectura → RF1, RF5; Monitor → todos).
