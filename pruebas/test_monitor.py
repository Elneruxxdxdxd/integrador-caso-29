"""Pruebas de los requisitos. Se corren con:  python -m unittest discover -s pruebas -v"""

import sys
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "flujo"))
import monitor  # noqa: E402

PARAMETROS = {"minutos_fuera_de_rango": 30, "minutos_sin_datos": 30,
              "temperatura_valida": [-10, 60], "humedad_valida": [0, 100]}
INICIO = datetime(2026, 12, 7, 8, 0)


def preparar(filas_csv):
    """Escribe un CSV temporal y lo lee con la configuración real del repositorio."""
    cultivos = monitor.cargar_cultivos()
    sensores = monitor.cargar_sensores(cultivos)
    carpeta = Path(tempfile.mkdtemp())
    (carpeta / "lecturas.csv").write_text("fecha_hora,sensor_id,temperatura,humedad\n" + filas_csv, encoding="utf-8")
    resultado = monitor.leer_lecturas(PARAMETROS, sensores, cultivos, carpeta)
    return sensores, resultado


def serie(sensor, temperaturas, humedad=70, cada=10):
    """Una lectura cada 'cada' minutos con las temperaturas dadas."""
    return "".join(f"{INICIO + timedelta(minutes=i * cada):%Y-%m-%d %H:%M},{sensor},{t},{humedad}\n"
                   for i, t in enumerate(temperaturas))


class PruebasRequisitos(unittest.TestCase):

    def test_rf1_lee_todas_las_lecturas(self):
        sensores, r = preparar(serie("S01", [24] * 6) + serie("S03", [25] * 6))
        self.assertEqual(len(r.lecturas), 12)

    def test_rf2_fuera_de_rango_mas_de_30_min_avisa(self):
        # jitomate máx 30 °C: 31 °C de 8:00 a 8:30 y vuelve a 25 a las 8:40 -> 40 min
        sensores, r = preparar(serie("S01", [31, 31, 31, 31, 25, 25]))
        alertas = monitor.detectar_fuera_de_rango(r.lecturas, sensores, PARAMETROS)
        self.assertEqual(len(alertas), 1)
        self.assertEqual(alertas[0].minutos, 40)

    def test_rf2_fuera_de_rango_30_min_o_menos_no_avisa(self):
        sensores, r = preparar(serie("S01", [31, 31, 31, 25, 25]))   # 8:00 a 8:30 = 30 min
        self.assertEqual(monitor.detectar_fuera_de_rango(r.lecturas, sensores, PARAMETROS), [])

    def test_rf3_cada_cultivo_tiene_su_rango(self):
        # 27.5 °C durante 1 h: fuera para fresa (máx 26), dentro para jitomate (máx 30)
        sensores, r = preparar(serie("S01", [27.5] * 7) + serie("S05", [27.5] * 7))
        alertas = monitor.detectar_fuera_de_rango(r.lecturas, sensores, PARAMETROS)
        self.assertEqual([a.sensor_id for a in alertas], ["S05"])

    def test_rf4_sensor_que_deja_de_enviar(self):
        # S03 manda 2 h; S04 deja de mandar a los 30 min
        sensores, r = preparar(serie("S03", [25] * 13) + serie("S04", [25] * 4))
        alertas = monitor.detectar_sin_datos(r.lecturas, sensores, PARAMETROS)
        s04 = [a for a in alertas if a.sensor_id == "S04"]
        self.assertEqual(len(s04), 1)
        self.assertTrue(s04[0].sigue_activa)

    def test_rf4_hueco_en_medio_avisa(self):
        filas = serie("S03", [25] * 3) + serie("S03", [25] * 3).replace("08:", "09:")
        sensores, r = preparar(filas)
        alertas = [a for a in monitor.detectar_sin_datos(r.lecturas, sensores, PARAMETROS) if a.sensor_id == "S03"]
        self.assertEqual(len(alertas), 1)
        self.assertFalse(alertas[0].sigue_activa)

    def test_rf5_datos_con_error_no_detienen_el_proceso(self):
        filas = (serie("S01", [24] * 3)
                 + "2026-12-07 08:30,S01,ERR,70\n"
                 + "2026-12-07 08:40,S01,-999,70\n"
                 + "fecha mala,S01,24,70\n"
                 + "2026-12-07 08:50,S01,24,150\n"
                 + "2026-12-07 09:00,S77,24,70\n"
                 + ",,,\n")
        sensores, r = preparar(filas)
        self.assertEqual(len(r.lecturas), 6)           # 3 buenas + 3 con algún dato inválido
        self.assertGreaterEqual(len(r.filas_con_error), 5)
        self.assertIn("S77", r.sensores_desconocidos)

    def test_rf5_formatos_alternos(self):
        sensores, r = preparar("07/12/2026 08:00,s01,\"24,5\",70\n")
        self.assertEqual(r.lecturas[0].valores["temperatura"], 24.5)
        self.assertEqual(r.lecturas[0].sensor_id, "S01")

    def test_rf6_no_repite_alertas_ya_enviadas(self):
        sensores, r = preparar(serie("S01", [31] * 5 + [25]))
        alerta = monitor.detectar_fuera_de_rango(r.lecturas, sensores, PARAMETROS)[0]
        self.assertEqual(monitor.alertas_nuevas([alerta], {"enviadas": []}), [alerta])
        self.assertEqual(monitor.alertas_nuevas([alerta], {"enviadas": [alerta.clave]}), [])

    def test_rf7_reporte_diario(self):
        sensores, r = preparar(serie("S01", [20, 25, 30, 35]))
        filas = monitor.resumen_del_dia(INICIO.date(), sensores, r, [])
        s01 = next(f for f in filas if f["sensor"] == "S01")
        self.assertEqual((s01["temp_min"], s01["temp_prom"], s01["temp_max"]), (20, 27.5, 35))
        self.assertEqual(s01["temp_en_rango_%"], 75)
        self.assertEqual(len(filas), len(sensores))


if __name__ == "__main__":
    unittest.main()
