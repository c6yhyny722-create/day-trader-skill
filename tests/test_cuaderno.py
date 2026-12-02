import importlib.util
import os
import unittest

RUTA = os.path.join(os.path.dirname(__file__), "..", "backtests", "cuaderno-candidatas", "cuaderno.py")
spec = importlib.util.spec_from_file_location("cuaderno", RUTA)
cuaderno = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cuaderno)


class Cuaderno(unittest.TestCase):
    def test_calma_marca_dias_nerviosos(self):
        # 400 días tranquilos y luego 20 días con saltos grandes
        dd, p = [], 100.0
        for i in range(420):
            p *= 1.001 if i < 400 else (1.08 if i % 2 else 0.93)
            dd.append({"t": i * 86400, "c": p})
        c = cuaderno.calma_por_dia(dd)
        self.assertTrue(c[390])
        self.assertFalse(c[415])

    def test_informe_sin_operaciones(self):
        self.assertIn("Todavía no hay operaciones cerradas", cuaderno.informe([], "2026-12-02"))

    def test_informe_cuenta_quitadas(self):
        filas = [dict({k: True for k in cuaderno.CANDIDATAS}, R=1.0),
                 dict({k: True for k in cuaderno.CANDIDATAS}, R=-1.0, calma_btc=False)]
        texto = cuaderno.informe(filas, "2026-12-02")
        self.assertIn("| Calma (BTC) | 1 | +1.000 | 1 | -1.000 |", texto)


if __name__ == "__main__":
    unittest.main()
