"""Fuente de datos simulada (FUENTE_DATOS=simulada): no inventa números, reutiliza las lecturas REALES del
dataset de captura (54 bananos, 3 zonas por toma) como si llegaran del sensor. Sirve para la demo cuando el
nodo no está transmitiendo. Cada sesión lleva simulada=true y la etapa que le pusieron los etiquetadores."""
import csv
import random
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from functools import lru_cache
from statistics import mean, mode

from . import sesiones
from .variables import FEATURES, de_zonas
from .config import settings

SERIE = "SIM-LOTE"  # serie de demostración armada con lecturas de distintos bananos, de E1 (verde) a E4 (maduro)


@lru_cache(maxsize=1)
def grupos() -> dict[str, dict]:
    """Una sesión por (banano, día de captura): promedio de las tomas válidas y de las 3 zonas."""
    filas = defaultdict(list)
    with open(settings.sim_dataset_path, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r.get("valido", "1") == "1":
                filas[f"{r['id_banano']}|{r['dias']}"].append(r)
    salida = {}
    for clave, rs in sorted(filas.items()):
        z = lambda c: mean(float(r[f"{c}_{p}"]) for r in rs for p in ("top", "mid", "bot"))
        clear = z("C")
        # Variables del modelo por captura (3 zonas), promediadas entre las capturas de la sesión
        por_captura = [de_zonas([{k: float(r[f"{k}_{p}"]) for k in "RGBHS"} for p in ("top", "mid", "bot")], float(r["mq_rs"]))
                       for r in rs]
        variables = {f: (mean(v) if (v := [x[f] for x in por_captura if x[f] is not None]) else None) for f in FEATURES}
        salida[clave] = {"banano": rs[0]["id_banano"], "tomas": len(rs), "c": clear, "variables": variables,
                         "r": z("R") * clear, "g": z("G") * clear, "b": z("B") * clear,
                         "cov": mean(float(r["mq_ratio"]) for r in rs),
                         "etapaReal": int(mode(int(r["estado"]) for r in rs))}
    return salida


def _fila(dispositivo: str, t0: float, g: dict) -> dict:
    return {"device_id": dispositivo, "t0": t0, "tomas": g["tomas"], "r": g["r"], "g": g["g"], "b": g["b"], "c": g["c"],
            "cov": g["cov"], **g["variables"]}


def elegir_grupo(banano: str, mediciones: list[dict]) -> str:
    """Para «Medir banano» en modo simulado: una lectura real con la misma etapa o la siguiente a la última."""
    gs = grupos()
    previas = [m["fila_sim"] for m in mediciones if m["banano"] == banano and m["fila_sim"] in gs]
    if previas:
        e = gs[previas[-1]]["etapaReal"]
        candidatos = [k for k, g in gs.items() if g["etapaReal"] in (e, min(e + 1, 4))]
    else:
        candidatos = list(gs)
    return random.choice(candidatos)


def cargar(mediciones: list[dict]) -> dict[str, list[dict]]:
    gs = grupos()
    ahora = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0)
    filas, extras = [], {}

    # Serie de demostración: 8 sesiones, 2 por etapa, una cada 12 h hasta hace 1 h
    por_etapa = defaultdict(list)
    for k, g in gs.items():
        por_etapa[g["etapaReal"]].append(k)
    serie = [k for e in (1, 2, 3, 4) for k in sorted(por_etapa[e])[:2]]
    for i, k in enumerate(serie):
        t0 = (ahora - timedelta(hours=1 + 12 * (len(serie) - 1 - i))).timestamp()
        filas.append(_fila(SERIE, t0, gs[k])); extras[(SERIE, round(t0))] = gs[k]

    # Cada banano del dataset con su sesión real (fecha aproximada: días antes de hoy según su día de captura)
    for k, g in gs.items():
        dias = float(k.split("|")[1])
        t0 = (ahora - timedelta(days=4 - dias, hours=3)).timestamp()
        filas.append(_fila(g["banano"], t0, g)); extras[(g["banano"], round(t0))] = g

    # Mediciones hechas con el botón
    for m in mediciones:
        if m.get("fila_sim") in gs:
            filas.append(_fila(m["banano"], m["desde"], gs[m["fila_sim"]])); extras[(m["banano"], round(m["desde"]))] = gs[m["fila_sim"]]

    datos = sesiones.construir(filas, [], 1)
    for banano, lista in datos.items():
        for s in lista:
            g = extras.get((banano, round(datetime.fromisoformat(s["fecha"]).timestamp())))
            s["simulada"] = True
            s["etapaReal"] = g["etapaReal"] if g else None
    return datos
