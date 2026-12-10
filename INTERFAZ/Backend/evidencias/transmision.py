"""Evidencia de transmisión (RNF01, KAN-46): tomas recibidas en TimescaleDB frente a las programadas.

La ESP32 envía una toma cada 10 s, así que en una hora se esperan 360. Con el túnel abierto y el .env de la base:
    python -m evidencias.transmision --horas 24
Escribe evidencias/resultados/transmision.csv (una fila por hora) e imprime el resumen:
tomas recibidas, porcentaje, tomas con los dos sensores y el corte más largo sin datos."""
import argparse
import csv
import time
from datetime import datetime, timezone
from pathlib import Path

from app import db
from app.config import settings

INTERVALO_SEG = 10
SQL = """
SELECT d.device_id::text AS device_id, d.unix_time AS t,
       BOOL_OR(m.name = 'tcs_r') AS color, BOOL_OR(m.name = 'mq135_ratio') AS gas
FROM data d JOIN measurement m ON m.id = d.variable_id
WHERE d.unix_time BETWEEN %(desde)s AND %(hasta)s
GROUP BY d.device_id, d.unix_time
ORDER BY d.device_id, d.unix_time
"""


def main(horas: float, salida: Path) -> dict:
    div = settings.divisor_tiempo
    hasta = time.time()
    desde = hasta - horas * 3600
    filas = db.consultar(SQL, {"desde": desde * div, "hasta": hasta * div})
    if not filas:
        print(f"No hay tomas en las últimas {horas:g} h.")
        return {}
    dispositivo = max({f["device_id"] for f in filas}, key=lambda d: sum(f["device_id"] == d for f in filas))
    tomas = [f for f in filas if f["device_id"] == dispositivo]
    seg = [float(f["t"]) / div for f in tomas]
    # La ventana empieza en la primera toma: antes de encender la placa no se esperaba nada
    inicio = max(desde, seg[0])
    esperadas = int((hasta - inicio) // INTERVALO_SEG)
    completas = sum(1 for f in tomas if f["color"] and f["gas"])
    huecos = [(b - a, a) for a, b in zip(seg, seg[1:])] + [(hasta - seg[-1], seg[-1])]
    mayor, desde_hueco = max(huecos)
    por_hora: dict[str, int] = {}
    for s in seg:
        h = datetime.fromtimestamp(s, timezone.utc).astimezone().strftime("%Y-%m-%d %H:00")
        por_hora[h] = por_hora.get(h, 0) + 1
    salida.parent.mkdir(parents=True, exist_ok=True)
    with open(salida, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["hora", "tomas_recibidas", "tomas_esperadas", "porcentaje"])
        for h, n in sorted(por_hora.items()):
            w.writerow([h, n, 3600 // INTERVALO_SEG, round(100 * n / (3600 / INTERVALO_SEG), 1)])
    r = {"dispositivo": dispositivo, "recibidas": len(tomas), "esperadas": esperadas,
         "porcentaje": round(100 * len(tomas) / max(esperadas, 1), 1),
         "con_ambos_sensores": completas, "porcentaje_completas": round(100 * completas / max(len(tomas), 1), 1),
         "mayor_corte_seg": round(mayor), "mayor_corte_desde": datetime.fromtimestamp(desde_hueco).strftime("%Y-%m-%d %H:%M")}
    print(f"Dispositivo {dispositivo}, desde {datetime.fromtimestamp(inicio):%Y-%m-%d %H:%M}:")
    print(f"  tomas recibidas {r['recibidas']} de {r['esperadas']} esperadas ({r['porcentaje']} %)")
    print(f"  con color y gas: {r['con_ambos_sensores']} ({r['porcentaje_completas']} %)")
    print(f"  corte más largo: {r['mayor_corte_seg']} s, desde {r['mayor_corte_desde']}")
    print(f"Detalle por hora en {salida}")
    return r


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--horas", type=float, default=24, help="ventana hacia atrás desde ahora (por defecto 24)")
    a = p.parse_args()
    main(a.horas, Path(__file__).parent / "resultados" / "transmision.csv")
