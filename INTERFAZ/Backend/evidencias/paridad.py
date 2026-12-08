"""Prueba de paridad (KAN-51): ¿las variables medidas en vivo caen en el rango del dataset para su etapa?

Uso, con el backend corriendo (FUENTE_DATOS=base) y después de medir con el botón 3 bananos de etapa conocida:
    python -m evidencias.paridad DEMO-VERDE=1 DEMO-PINTON=3 DEMO-MADURO=4
Escribe evidencias/resultados/paridad.csv. «dentro» = el valor en vivo está entre el percentil 5 y el 95
de las capturas del dataset con esa etapa."""
import csv
import json
import sys
import urllib.parse
import urllib.request
from pathlib import Path
from statistics import quantiles

from app import simulador
from app.variables import FEATURES, de_zonas

API = "http://127.0.0.1:8000"


def rangos_dataset() -> dict:
    """{etapa: {variable: (p5, p95)}} a partir de cada captura del dataset (3 zonas)."""
    por_etapa: dict = {}
    with open(simulador.settings.sim_dataset_path, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r.get("valido", "1") != "1":
                continue
            v = de_zonas([{k: float(r[f"{k}_{p}"]) for k in "RGBHS"} for p in ("top", "mid", "bot")], float(r["mq_rs"]))
            for k, x in v.items():
                if x is not None:
                    por_etapa.setdefault(int(r["estado"]), {}).setdefault(k, []).append(x)
    return {e: {k: (q[0], q[-1]) for k, xs in d.items() if (q := quantiles(xs, n=20))} for e, d in por_etapa.items()}


def main(pares: list[str]) -> None:
    rangos = rangos_dataset()
    filas = []
    for par in pares:
        banano, etapa = par.rsplit("=", 1)
        etapa = int(etapa)
        url = f"{API}/api/bananos/{urllib.parse.quote(banano)}/sesiones"
        s = json.load(urllib.request.urlopen(url))[-1]
        v = s.get("variablesModelo") or {}
        dentro = 0
        for k in FEATURES:
            lo, hi = rangos[etapa].get(k, (None, None))
            ok = v.get(k) is not None and lo is not None and lo <= v[k] <= hi
            dentro += ok
            filas.append({"banano": banano, "etapa_real": etapa, "etapa_modelo": s["etapa"], "confianza": s.get("confianzaEtapa"),
                          "variable": k, "valor_vivo": v.get(k), "p5_dataset": lo, "p95_dataset": hi, "dentro": ok})
        print(f"{banano}: real E{etapa}, modelo E{s['etapa']} ({s.get('confianzaEtapa')}), variables dentro del rango {dentro}/{len(FEATURES)}")
    salida = Path(__file__).parent / "resultados" / "paridad.csv"
    salida.parent.mkdir(exist_ok=True)
    with open(salida, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0]))
        w.writeheader()
        w.writerows(filas)
    print(f"Detalle en {salida}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("Uso: python -m evidencias.paridad BANANO=ETAPA [BANANO=ETAPA ...]")
    main(sys.argv[1:])
