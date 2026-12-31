"""Revisión semanal del bot 2027 (solo lectura: no baja datos ni cambia nada).

    python3 backtests/bot-2027/revisar.py [--cuaderno RUTA] [--dias 7]

1) Comprueba que el código congelado es idéntico al del 30/12/2026 (huella SHA-256).
2) Saca del cuaderno las estadísticas de la semana. Termina con error (1) si el código congelado cambió.
"""
import argparse
import hashlib
import json
import os
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

AQUI = os.path.dirname(os.path.abspath(__file__))
CONGELADO = os.path.join(AQUI, "..", "cuaderno-2027", "congelado")
HUELLAS = {
    "cripto.py": "c4e01edd1db882efb56c6188fb00641159703482c5a4488014d3994addf51581",
    "expertos.py": "b7cba6a8416df556439dc0265f8f86d66881faae85650c2718f90b01df004bd0",
    "pro.py": "53dc28188488353b4c31f98372fb23ce25a0e260c1c4e33431ec2b316a46d491",
}


def cambiados(carpeta=CONGELADO):
    """Ficheros congelados que faltan o no coinciden con su huella."""
    mal = []
    for f, h in HUELLAS.items():
        try:
            contenido = (Path(carpeta) / f).read_bytes()
        except OSError:
            mal.append(f)
            continue
        if hashlib.sha256(contenido).hexdigest() != h:
            mal.append(f)
    return mal


def bloque(nombre, ops):
    if not ops:
        return "| %s | 0 | - | - | - |" % nombre
    r = [f["R"] for f in ops]
    return "| %s | %d | %+.2f | %+.3f | %.0f %% |" % (nombre, len(r), sum(r), sum(r) / len(r), 100 * sum(x > 0 for x in r) / len(r))


def instante(texto):
    zona = timezone.utc if texto.endswith(" UTC") else ZoneInfo("Europe/Madrid")
    return datetime.strptime(texto.removesuffix(" UTC"), "%d/%m/%Y %H:%M").replace(tzinfo=zona)


def informe(doc, dias=7):
    act = instante(doc["actualizado"])
    corte = act - timedelta(days=dias)
    cer = [f for f in doc["senales"].values() if f.get("estado") == "cerrada"
           and corte <= instante(f["cierre_madrid"]) <= act]
    vig = doc["vigilancia"]
    L = ["Cuaderno actualizado: %s (Madrid). Operaciones cerradas en los %d días anteriores:" % (doc["actualizado"], dias), "",
         "| Grupo | Operaciones | R total | R medio | Ganadoras |", "|---|---|---|---|---|",
         bloque("Regla con calma", [f for f in cer if f.get("calma") is True]),
         bloque("Quitadas por la calma", [f for f in cer if f.get("calma") is False]), "",
         "| Versión (desde el inicio) | Ganancia % | Caída % |", "|---|---|---|"]
    L += ["| %s | %s | %s |" % (k, v.get("ganancia_%", "-"), v.get("caida_%", "-")) for k, v in doc["resumen"].items()]
    fin_utc = act.astimezone(timezone.utc).date()
    inicio_utc = fin_utc - timedelta(days=dias)
    # La fila guarda la exposición del día, con el resultado del día siguiente.
    h = [x for x in vig["exposicion_diaria"] if "estimado_mitad_pct" in x and
         inicio_utc <= date.fromisoformat(x["dia"]) + timedelta(days=1) < fin_utc]
    if h:
        L += ["", "BTC, mitad y mitad, suma de %d observaciones: estimado %+.2f %%, observado %+.2f %%." % (
            len(h), sum(x["estimado_mitad_pct"] for x in h), sum(x["observado_mitad_pct"] for x in h))]
    L += ["", "Incidencias de datos: %s." % (", ".join(vig["incidencias_datos"]) or "ninguna")]
    return "\n".join(L)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--cuaderno", default=os.path.join(AQUI, "..", "cuaderno-2027", "cuaderno.json"))
    a.add_argument("--dias", type=int, default=7)
    args = a.parse_args()
    if args.dias <= 0:
        a.error("--dias debe ser un entero positivo")
    mal = cambiados()
    print("Código congelado: %s" % ("CAMBIADO: " + ", ".join(mal) if mal else "intacto"))
    if not os.path.exists(args.cuaderno):
        print("No hay cuaderno.json todavía: sin estadísticas.")
    else:
        with open(args.cuaderno, encoding="utf-8") as cuaderno:
            print(informe(json.load(cuaderno), args.dias))
    return 1 if mal else 0


if __name__ == "__main__":
    sys.exit(main())
