import importlib.util
import io
import sys
from contextlib import redirect_stdout
from datetime import datetime, timezone
from unittest.mock import patch
import os
import tempfile
from pathlib import Path
from shutil import copyfile
import unittest

BOT = os.path.join(os.path.dirname(__file__), "..", "backtests", "bot-2027")


def cargar(nombre):
    s = importlib.util.spec_from_file_location("bot2027_" + nombre, os.path.join(BOT, nombre + ".py"))
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    return m


class Bot2027(unittest.TestCase):
    def test_primer_dia_sin_posiciones(self):
        f = cargar("bot").peso_previo
        d = 20000; pesos = {d - 2: -0.3, d - 1: -0.31, d: -0.32}
        self.assertEqual(f(pesos, d - 2, d * 86400), 0.0)      # primer día: entrada entera
        self.assertEqual(f(pesos, d - 1, d * 86400), -0.31)    # segundo día: ya había posición
        self.assertEqual(f(pesos, None, d * 86400), 0.0)

    def test_ficha_a_medianoche_muestra_entrada_entera(self):
        bot = cargar("bot")
        d = int(datetime(2027, 1, 1, tzinfo=timezone.utc).timestamp()) // 86400
        peso = -969 / (bot.ap.ESCALA * bot.PESO_TSMOM * 10000)
        pesos = {"BTC": {d - 2: peso + 0.001, d - 1: peso}}
        hoy = {"BTC": {"w": peso, "posicion": "VENTA"}}
        salida = io.StringIO()
        with patch.object(sys, "argv", ["bot.py", "--ahora", "2027-01-01 00:01"]), \
                patch.object(bot.ap, "MONEDAS", ["BTC"]), patch.object(bot.ap, "bajar", return_value=[]), \
                patch.object(bot.ap, "pata1", return_value=[]), \
                patch.object(bot.ap, "pata2", return_value=([], [], hoy, pesos)), \
                patch.object(bot.time, "sleep"), redirect_stdout(salida):
            bot.main()
        self.assertIn("| BTC | 🔴 VENTA | 969 $ | -969 $ |", salida.getvalue())

    def test_congelado_intacto(self):
        r = cargar("revisar")
        self.assertEqual(r.cambiados(), [])
        with tempfile.TemporaryDirectory() as t:
            self.assertEqual(len(r.cambiados(t)), 3)
            for nombre in r.HUELLAS:
                copyfile(Path(r.CONGELADO) / nombre, Path(t) / nombre)
            self.assertEqual(r.cambiados(t), [])
            with (Path(t) / "pro.py").open("ab") as copia:
                copia.write(b"\n# cambio de prueba\n")
            self.assertEqual(r.cambiados(t), ["pro.py"])

    def test_informe_semana(self):
        op = lambda R, calma, dia: {"estado": "cerrada", "R": R, "calma": calma, "cierre_madrid": dia + " 10:00"}
        doc = {"actualizado": "10/01/2027 09:00", "resumen": {}, "vigilancia": {"exposicion_diaria": [
                   {"dia": "2027-01-01", "estimado_mitad_pct": 100.0, "observado_mitad_pct": 100.0},
                   {"dia": "2027-01-08", "estimado_mitad_pct": -1.0, "observado_mitad_pct": -2.0},
                   {"dia": "2027-01-09", "estimado_mitad_pct": 100.0, "observado_mitad_pct": 100.0},
               ], "incidencias_datos": []},
               "senales": {"a": op(2.0, True, "08/01/2027"), "b": op(-1.0, True, "09/01/2027"),
                           "c": op(-1.0, False, "09/01/2027"), "d": op(2.0, True, "01/01/2027"),
                           "e": op(99.0, True, "10/01/2027")}}
        t = cargar("revisar").informe(doc)
        self.assertIn("| Regla con calma | 2 | +1.00 | +0.500 | 50 % |", t)
        self.assertIn("| Quitadas por la calma | 1 | -1.00 | -1.000 | 0 % |", t)
        self.assertIn("suma de 1 observaciones: estimado -1.00 %, observado -2.00 %", t)

    def test_cambio_de_bloque_4h(self):
        # La última hora de un bloque de 4h usa el bloque anterior, como el registro y el script de Pine.
        s = importlib.util.spec_from_file_location(
            "cripto_congelado", os.path.join(BOT, "..", "cuaderno-2027", "congelado", "cripto.py"))
        cr = importlib.util.module_from_spec(s); s.loader.exec_module(cr)
        t0 = int(datetime(2027, 1, 1, tzinfo=timezone.utc).timestamp())
        v4 = [{"t": t0 - 14400 * (60 - i), "o": 1.0, "h": 1.0, "l": 1.0, "c": 100.0 + i} for i in range(62)]
        cierre = {b["t"]: b["c"] for b in v4}
        self.assertEqual(cr.contexto(v4, t0 + 3 * 3600)[0], cierre[t0 - 14400])   # 03:00 -> bloque 20:00
        self.assertEqual(cr.contexto(v4, t0 + 4 * 3600)[0], cierre[t0])           # 04:00 -> bloque 00:00
        self.assertEqual(cr.contexto(v4, t0)[0], cierre[t0 - 14400])              # 00:00 -> bloque 20:00


if __name__ == "__main__":
    unittest.main()
