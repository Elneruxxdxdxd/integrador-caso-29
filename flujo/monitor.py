"""Monitor de sensores del invernadero (caso 29).

Dos tareas, cada una la dispara un workflow de GitHub Actions:

    python flujo/monitor.py alertas   -> cada hora: busca lecturas fuera de rango
                                         por más de N minutos y sensores sin datos,
                                         y avisa al encargado por correo.
    python flujo/monitor.py reporte   -> cada noche: arma el reporte diario y lo
                                         envía al encargado.

Opciones: --sin-correo (no envía, solo imprime; para pruebas locales)
          --fecha AAAA-MM-DD (solo para "reporte": día a reportar)

Solo usa la librería estándar de Python.
"""

import argparse
import csv
import json
import os
import smtplib
import sys
import unicodedata
from dataclasses import dataclass, field
from datetime import datetime, timedelta, date
from email.message import EmailMessage
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
CARPETA_DATOS = RAIZ / "datos"
CARPETA_CONFIG = RAIZ / "config"
CARPETA_REPORTES = RAIZ / "reportes"
ARCHIVO_ESTADO = RAIZ / "estado" / "alertas_enviadas.json"
ARCHIVO_HISTORIAL = RAIZ / "estado" / "historial_alertas.csv"

VARIABLES = ("temperatura", "humedad")
UNIDADES = {"temperatura": "°C", "humedad": "%"}

# Nombres de columna que aceptamos en el archivo de sensores (sin acentos, en minúsculas).
ALIAS_COLUMNAS = {
    "fecha_hora": {"fecha_hora", "fechahora", "fecha", "timestamp", "hora", "datetime", "fecha y hora"},
    "sensor_id": {"sensor_id", "sensor", "id_sensor", "idsensor", "id"},
    "temperatura": {"temperatura", "temp", "temperatura_c", "temp_c", "t"},
    "humedad": {"humedad", "hum", "humedad_%", "humedad_relativa", "hr", "h"},
    "cultivo": {"cultivo", "cultivos"},
    "nave": {"nave", "zona", "invernadero", "seccion"},
}
FORMATOS_FECHA = (
    "%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%dT%H:%M",
    "%d/%m/%Y %H:%M:%S", "%d/%m/%Y %H:%M", "%d-%m-%Y %H:%M:%S", "%d-%m-%Y %H:%M",
)


# ----------------------------------------------------------------- clases del dominio

@dataclass
class Cultivo:
    nombre: str
    rangos: dict  # variable -> (mínimo, máximo)

    def en_rango(self, variable, valor):
        minimo, maximo = self.rangos[variable]
        return minimo <= valor <= maximo


@dataclass
class Sensor:
    sensor_id: str
    nave: str
    cultivo: Cultivo | None


@dataclass
class Lectura:
    fecha_hora: datetime
    sensor_id: str
    valores: dict  # variable -> float o None si el dato no sirve


@dataclass
class Alerta:
    tipo: str            # "fuera_de_rango" o "sin_datos"
    sensor_id: str
    nave: str
    cultivo: str
    variable: str        # "temperatura", "humedad" o "-" para sin_datos
    inicio: datetime
    fin: datetime
    detalle: str
    sigue_activa: bool = False

    @property
    def clave(self):
        """Identifica la alerta para no mandarla dos veces."""
        return f"{self.tipo}|{self.sensor_id}|{self.variable}|{self.inicio:%Y-%m-%d %H:%M}"

    @property
    def minutos(self):
        return int((self.fin - self.inicio).total_seconds() // 60)

    def texto(self):
        estado = "SIGUE ACTIVA" if self.sigue_activa else f"hasta {self.fin:%H:%M}"
        if self.tipo == "fuera_de_rango":
            titulo = f"{self.variable.upper()} FUERA DE RANGO"
        else:
            titulo = "SENSOR SIN DATOS"
        return (f"[{titulo}] {self.sensor_id} ({self.nave}, {self.cultivo}) "
                f"desde {self.inicio:%Y-%m-%d %H:%M} {estado} ({self.minutos} min). {self.detalle}")


@dataclass
class ResultadoLectura:
    lecturas: list = field(default_factory=list)
    filas_con_error: list = field(default_factory=list)   # (archivo, fila, motivo)
    sensores_desconocidos: set = field(default_factory=set)


# ----------------------------------------------------------------- utilidades

def normalizar(texto):
    """'Humedad (%)' -> 'humedad (%)', 'Jitomate ' -> 'jitomate'; quita acentos."""
    texto = unicodedata.normalize("NFKD", str(texto)).encode("ascii", "ignore").decode()
    return texto.strip().lower()


def a_numero(texto):
    texto = str(texto).strip().replace(",", ".")
    if texto == "":
        return None
    try:
        return float(texto)
    except ValueError:
        return None


def a_fecha(texto):
    texto = str(texto).strip()
    for formato in FORMATOS_FECHA:
        try:
            return datetime.strptime(texto, formato)
        except ValueError:
            pass
    return None


def abrir_csv(ruta):
    """Abre un CSV separado por coma o punto y coma, con o sin BOM."""
    contenido = ruta.read_text(encoding="utf-8-sig")
    primera = contenido.splitlines()[0] if contenido else ""
    separador = ";" if primera.count(";") > primera.count(",") else ","
    return list(csv.DictReader(contenido.splitlines(), delimiter=separador))


def columna(fila, nombre):
    """Busca el valor de una columna aceptando sus nombres alternativos."""
    for clave, valor in fila.items():
        if clave is not None and normalizar(clave) in ALIAS_COLUMNAS[nombre]:
            return valor
    return None


# ----------------------------------------------------------------- configuración

def cargar_parametros():
    return json.loads((CARPETA_CONFIG / "parametros.json").read_text(encoding="utf-8"))


def cargar_cultivos():
    cultivos = {}
    for fila in abrir_csv(CARPETA_CONFIG / "cultivos.csv"):
        nombre = normalizar(fila["cultivo"])
        cultivos[nombre] = Cultivo(nombre, {
            "temperatura": (float(fila["temp_min"]), float(fila["temp_max"])),
            "humedad": (float(fila["hum_min"]), float(fila["hum_max"])),
        })
    return cultivos


def cargar_sensores(cultivos):
    sensores = {}
    for fila in abrir_csv(CARPETA_CONFIG / "sensores.csv"):
        sensor_id = fila["sensor_id"].strip().upper()
        sensores[sensor_id] = Sensor(sensor_id, fila["nave"].strip(), cultivos.get(normalizar(fila["cultivo"])))
    return sensores


# ----------------------------------------------------------------- lectura del archivo de sensores

def leer_lecturas(parametros, sensores, cultivos, carpeta=CARPETA_DATOS):
    """Lee todos los CSV de la carpeta datos/. Las filas dañadas no detienen el proceso:
    se apartan en filas_con_error. Un valor imposible (p. ej. -999 o 150 %) se guarda
    como None, es decir, el sensor no mandó un dato útil."""
    resultado = ResultadoLectura()
    vistas = set()
    limites = {"temperatura": parametros["temperatura_valida"], "humedad": parametros["humedad_valida"]}

    for ruta in sorted(carpeta.glob("*.csv")):
        try:
            filas = abrir_csv(ruta)
        except (UnicodeDecodeError, csv.Error) as error:
            resultado.filas_con_error.append((ruta.name, 0, f"no se pudo leer el archivo: {error}"))
            continue
        for numero, fila in enumerate(filas, start=2):
            fecha = a_fecha(columna(fila, "fecha_hora") or "")
            sensor_id = (columna(fila, "sensor_id") or "").strip().upper()
            if fecha is None or not sensor_id:
                resultado.filas_con_error.append((ruta.name, numero, "fecha u identificador de sensor ilegible"))
                continue

            # Si el archivo trae el cultivo, se usa aunque el sensor no esté dado de alta.
            cultivo_fila = columna(fila, "cultivo")
            if sensor_id not in sensores:
                cultivo = cultivos.get(normalizar(cultivo_fila)) if cultivo_fila else None
                if cultivo is None:
                    resultado.sensores_desconocidos.add(sensor_id)
                    resultado.filas_con_error.append((ruta.name, numero, f"sensor {sensor_id} sin cultivo asignado"))
                    continue
                sensores[sensor_id] = Sensor(sensor_id, (columna(fila, "nave") or "-").strip(), cultivo)

            valores = {}
            for variable in VARIABLES:
                valor = a_numero(columna(fila, variable) or "")
                minimo, maximo = limites[variable]
                if valor is None or not (minimo <= valor <= maximo):
                    valor = None
                valores[variable] = valor
            malas = [v for v in VARIABLES if valores[v] is None]
            if malas:
                resultado.filas_con_error.append(
                    (ruta.name, numero, f"{sensor_id} {fecha:%Y-%m-%d %H:%M}: dato inválido o vacío en {', '.join(malas)}"))

            llave = (fecha, sensor_id)
            if llave in vistas:          # fila repetida
                continue
            vistas.add(llave)
            resultado.lecturas.append(Lectura(fecha, sensor_id, valores))

    resultado.lecturas.sort(key=lambda l: (l.sensor_id, l.fecha_hora))
    return resultado


# ----------------------------------------------------------------- detección

def lecturas_por_sensor(lecturas):
    agrupadas = {}
    for lectura in lecturas:
        agrupadas.setdefault(lectura.sensor_id, []).append(lectura)
    return agrupadas


def detectar_fuera_de_rango(lecturas, sensores, parametros):
    """Un episodio empieza en la primera lectura fuera de rango y termina en la primera
    lectura que vuelve al rango (o en la última fuera de rango si sigue así). Si el sensor
    se queda callado más de 'minutos_sin_datos', el episodio se corta: no sabemos qué pasó."""
    limite = timedelta(minutes=parametros["minutos_fuera_de_rango"])
    hueco = timedelta(minutes=parametros["minutos_sin_datos"])
    alertas = []

    for sensor_id, serie in lecturas_por_sensor(lecturas).items():
        sensor = sensores.get(sensor_id)
        if sensor is None or sensor.cultivo is None:
            continue
        for variable in VARIABLES:
            validas = [l for l in serie if l.valores[variable] is not None]
            inicio = ultima_fuera = anterior = None
            extremo = None

            def cerrar(fin, sigue_activa):
                if inicio is not None and fin - inicio > limite:
                    minimo, maximo = sensor.cultivo.rangos[variable]
                    alertas.append(Alerta(
                        "fuera_de_rango", sensor_id, sensor.nave, sensor.cultivo.nombre, variable,
                        inicio, fin,
                        f"Rango de {sensor.cultivo.nombre}: {minimo:g}-{maximo:g} {UNIDADES[variable]}; "
                        f"valor más alejado: {extremo:g} {UNIDADES[variable]}.",
                        sigue_activa))

            for lectura in validas:
                valor = lectura.valores[variable]
                if inicio is not None and lectura.fecha_hora - anterior > hueco:
                    cerrar(ultima_fuera, False)
                    inicio = None
                if sensor.cultivo.en_rango(variable, valor):
                    if inicio is not None:
                        cerrar(lectura.fecha_hora, False)
                        inicio = None
                else:
                    minimo, maximo = sensor.cultivo.rangos[variable]
                    if inicio is None:
                        inicio, extremo = lectura.fecha_hora, valor
                    centro = (minimo + maximo) / 2
                    if abs(valor - centro) > abs(extremo - centro):
                        extremo = valor
                    ultima_fuera = lectura.fecha_hora
                anterior = lectura.fecha_hora
            if inicio is not None:
                cerrar(ultima_fuera, True)
    return alertas


def detectar_sin_datos(lecturas, sensores, parametros):
    """Un sensor 'deja de enviar' si pasan más de 'minutos_sin_datos' entre dos lecturas
    útiles, o si su última lectura útil quedó atrás respecto a la lectura más reciente del
    archivo. Se toma la hora del archivo (no la del reloj) para que la prueba con datos
    de otro día dé el mismo resultado."""
    hueco = timedelta(minutes=parametros["minutos_sin_datos"])
    utiles = [l for l in lecturas if any(v is not None for v in l.valores.values())]
    if not utiles:
        return []
    ultima_del_archivo = max(l.fecha_hora for l in utiles)
    primera_del_archivo = min(l.fecha_hora for l in utiles)
    por_sensor = lecturas_por_sensor(utiles)
    alertas = []

    for sensor_id, sensor in sensores.items():
        cultivo = sensor.cultivo.nombre if sensor.cultivo else "sin cultivo"
        serie = por_sensor.get(sensor_id, [])
        if not serie:
            alertas.append(Alerta("sin_datos", sensor_id, sensor.nave, cultivo, "-",
                                  primera_del_archivo, ultima_del_archivo,
                                  "No hay ninguna lectura útil de este sensor en el archivo.", True))
            continue
        for anterior, siguiente in zip(serie, serie[1:]):
            if siguiente.fecha_hora - anterior.fecha_hora > hueco:
                alertas.append(Alerta("sin_datos", sensor_id, sensor.nave, cultivo, "-",
                                      anterior.fecha_hora, siguiente.fecha_hora,
                                      "El sensor volvió a enviar datos.", False))
        if ultima_del_archivo - serie[-1].fecha_hora > hueco:
            alertas.append(Alerta("sin_datos", sensor_id, sensor.nave, cultivo, "-",
                                  serie[-1].fecha_hora, ultima_del_archivo,
                                  "Revisar batería, cable o conexión del sensor.", True))
    return alertas


# ----------------------------------------------------------------- avisos

def enviar_correo(asunto, cuerpo, adjuntos=(), sin_correo=False):
    """Envía al encargado. Usuario, contraseña de aplicación y destinatario vienen de
    GitHub Secrets (variables de entorno), nunca del código."""
    if sin_correo:
        print(f"--- (sin correo) {asunto}\n{cuerpo}")
        return
    parametros = cargar_parametros()
    usuario = os.environ.get("SMTP_USUARIO")
    clave = os.environ.get("SMTP_CLAVE")
    destino = os.environ.get("CORREO_ENCARGADO")
    if not (usuario and clave and destino):
        sys.exit("Faltan los secretos SMTP_USUARIO, SMTP_CLAVE o CORREO_ENCARGADO.")
    mensaje = EmailMessage()
    mensaje["Subject"] = asunto
    mensaje["From"] = usuario
    mensaje["To"] = destino
    mensaje.set_content(cuerpo)
    for ruta in adjuntos:
        mensaje.add_attachment(ruta.read_bytes(), maintype="text", subtype="csv", filename=ruta.name)
    with smtplib.SMTP_SSL(parametros["smtp_servidor"], parametros["smtp_puerto"]) as servidor:
        servidor.login(usuario, clave)
        servidor.send_message(mensaje)
    print(f"Correo enviado a {destino}: {asunto}")


def alertas_nuevas(alertas, estado):
    """Quita las alertas que ya se avisaron en una corrida anterior."""
    return [a for a in alertas if a.clave not in estado["enviadas"]]


def cargar_estado():
    if ARCHIVO_ESTADO.exists():
        return json.loads(ARCHIVO_ESTADO.read_text(encoding="utf-8"))
    return {"enviadas": []}


def guardar_estado(estado, nuevas):
    ARCHIVO_ESTADO.parent.mkdir(exist_ok=True)
    estado["enviadas"] = sorted(set(estado["enviadas"]) | {a.clave for a in nuevas})
    ARCHIVO_ESTADO.write_text(json.dumps(estado, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    nuevo_archivo = not ARCHIVO_HISTORIAL.exists()
    with ARCHIVO_HISTORIAL.open("a", newline="", encoding="utf-8") as archivo:
        escritor = csv.writer(archivo)
        if nuevo_archivo:
            escritor.writerow(["avisada_en", "tipo", "sensor", "nave", "cultivo", "variable", "inicio", "fin", "minutos"])
        avisada = datetime.now().strftime("%Y-%m-%d %H:%M")
        for a in nuevas:
            escritor.writerow([avisada, a.tipo, a.sensor_id, a.nave, a.cultivo, a.variable,
                               f"{a.inicio:%Y-%m-%d %H:%M}", f"{a.fin:%Y-%m-%d %H:%M}", a.minutos])


def analizar():
    """Carga configuración y lecturas y devuelve todo lo que necesitan las dos tareas."""
    parametros = cargar_parametros()
    cultivos = cargar_cultivos()
    sensores = cargar_sensores(cultivos)
    resultado = leer_lecturas(parametros, sensores, cultivos)
    alertas = (detectar_fuera_de_rango(resultado.lecturas, sensores, parametros)
               + detectar_sin_datos(resultado.lecturas, sensores, parametros))
    alertas.sort(key=lambda a: (a.inicio, a.sensor_id))
    return sensores, resultado, alertas


def tarea_alertas(sin_correo=False):
    sensores, resultado, alertas = analizar()
    estado = cargar_estado()
    nuevas = alertas_nuevas(alertas, estado)
    print(f"Lecturas: {len(resultado.lecturas)} | filas con error: {len(resultado.filas_con_error)} "
          f"| alertas detectadas: {len(alertas)} | nuevas: {len(nuevas)}")
    if not nuevas:
        return nuevas
    cuerpo = ["Hola. El monitor del invernadero detectó lo siguiente:", ""]
    cuerpo += [f"- {a.texto()}" for a in nuevas]
    if resultado.sensores_desconocidos:
        cuerpo += ["", "Sensores en el archivo sin cultivo asignado (no se pudieron revisar): "
                   + ", ".join(sorted(resultado.sensores_desconocidos))]
    cuerpo += ["", "Mensaje automático. No es necesario responder."]
    enviar_correo(f"Invernadero: {len(nuevas)} alerta(s) nueva(s)", "\n".join(cuerpo), sin_correo=sin_correo)
    if not sin_correo:
        guardar_estado(estado, nuevas)   # solo se marcan como enviadas si el correo salió
    return nuevas


# ----------------------------------------------------------------- reporte diario

def resumen_del_dia(dia, sensores, resultado, alertas):
    filas = []
    del_dia = [l for l in resultado.lecturas if l.fecha_hora.date() == dia]
    por_sensor = lecturas_por_sensor(del_dia)
    for sensor_id in sorted(sensores):
        sensor = sensores[sensor_id]
        serie = por_sensor.get(sensor_id, [])
        fila = {"sensor": sensor_id, "nave": sensor.nave,
                "cultivo": sensor.cultivo.nombre if sensor.cultivo else "sin cultivo",
                "lecturas": len(serie),
                "lecturas_sin_dato": sum(1 for l in serie if any(v is None for v in l.valores.values()))}
        for variable in VARIABLES:
            valores = [l.valores[variable] for l in serie if l.valores[variable] is not None]
            corto = "temp" if variable == "temperatura" else "hum"
            if valores and sensor.cultivo:
                en_rango = sum(1 for v in valores if sensor.cultivo.en_rango(variable, v))
                fila[f"{corto}_min"] = round(min(valores), 1)
                fila[f"{corto}_prom"] = round(sum(valores) / len(valores), 1)
                fila[f"{corto}_max"] = round(max(valores), 1)
                fila[f"{corto}_en_rango_%"] = round(100 * en_rango / len(valores))
            else:
                fila.update({f"{corto}_min": "-", f"{corto}_prom": "-", f"{corto}_max": "-", f"{corto}_en_rango_%": "-"})
        fila["alertas_fuera_de_rango"] = sum(1 for a in alertas if a.sensor_id == sensor_id
                                             and a.tipo == "fuera_de_rango" and a.inicio.date() == dia)
        fila["alertas_sin_datos"] = sum(1 for a in alertas if a.sensor_id == sensor_id
                                        and a.tipo == "sin_datos" and a.inicio.date() <= dia <= a.fin.date())
        filas.append(fila)
    return filas


def tarea_reporte(fecha=None, sin_correo=False):
    sensores, resultado, alertas = analizar()
    if fecha:
        dia = date.fromisoformat(fecha)
    elif resultado.lecturas:
        dia = max(l.fecha_hora for l in resultado.lecturas).date()
    else:
        dia = datetime.now().date()

    filas = resumen_del_dia(dia, sensores, resultado, alertas)
    alertas_dia = [a for a in alertas if a.inicio.date() <= dia <= a.fin.date()]
    CARPETA_REPORTES.mkdir(exist_ok=True)

    ruta_csv = CARPETA_REPORTES / f"reporte-{dia}.csv"
    with ruta_csv.open("w", newline="", encoding="utf-8") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=list(filas[0].keys()))
        escritor.writeheader()
        escritor.writerows(filas)

    lineas = [f"# Reporte diario del invernadero · {dia}", "",
              f"Lecturas del día: {sum(f['lecturas'] for f in filas)} · "
              f"Alertas del día: {len(alertas_dia)} · "
              f"Filas con error en el archivo: {len(resultado.filas_con_error)}", "",
              "| Sensor | Nave | Cultivo | Lecturas | Temp mín/prom/máx (°C) | Temp en rango | "
              "Hum mín/prom/máx (%) | Hum en rango | Alertas |",
              "|---|---|---|---|---|---|---|---|---|"]
    for f in filas:
        lineas.append(
            f"| {f['sensor']} | {f['nave']} | {f['cultivo']} | {f['lecturas']} | "
            f"{f['temp_min']} / {f['temp_prom']} / {f['temp_max']} | {f['temp_en_rango_%']} % | "
            f"{f['hum_min']} / {f['hum_prom']} / {f['hum_max']} | {f['hum_en_rango_%']} % | "
            f"{f['alertas_fuera_de_rango'] + f['alertas_sin_datos']} |")
    lineas += ["", "## Alertas del día", ""]
    lineas += [f"- {a.texto()}" for a in alertas_dia] or ["- Ninguna."]
    if resultado.filas_con_error:
        lineas += ["", "## Filas del archivo con datos inválidos", ""]
        lineas += [f"- {archivo}, fila {fila}: {motivo}" for archivo, fila, motivo in resultado.filas_con_error]
    texto = "\n".join(lineas) + "\n"
    ruta_md = CARPETA_REPORTES / f"reporte-{dia}.md"
    ruta_md.write_text(texto, encoding="utf-8")

    enviar_correo(f"Invernadero: reporte diario {dia}", texto, adjuntos=[ruta_csv], sin_correo=sin_correo)
    print(f"Reporte guardado en {ruta_md.relative_to(RAIZ)} y {ruta_csv.relative_to(RAIZ)}")
    return filas


def main():
    parser = argparse.ArgumentParser(description="Monitor de sensores del invernadero")
    parser.add_argument("tarea", choices=["alertas", "reporte"])
    parser.add_argument("--fecha", help="Día del reporte, AAAA-MM-DD")
    parser.add_argument("--sin-correo", action="store_true", help="Solo imprime, no envía correo")
    args = parser.parse_args()
    if args.tarea == "alertas":
        tarea_alertas(args.sin_correo)
    else:
        tarea_reporte(args.fecha, args.sin_correo)


if __name__ == "__main__":
    main()
