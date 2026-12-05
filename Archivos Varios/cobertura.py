#!/usr/bin/env python3
"""
Cobertura del dataset (apoya A06 y A07.x).

Una SESION es una pareja (id_banano, dias). Para cada banano reporta cuantas
tomas y sesiones tiene, cuantas son validas (valido = 1), el rango de dias
cubierto y los huecos (dias sin sesion entre el primero y el ultimo).

Uso (desde PI2/Banano-iot):
    python scripts/cobertura.py                       # usa datasets/dataset_completo.csv
    python scripts/cobertura.py datasets/otro.csv
    python scripts/cobertura.py -o informes/cobertura.md

Solo usa la libreria estandar de Python.
"""
import argparse
import csv
import os
import sys
from collections import defaultdict


def leer(ruta):
    with open(ruta, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("csv", nargs="?", default="datasets/dataset_completo.csv")
    ap.add_argument("-o", "--salida", default="informes/cobertura.md")
    ap.add_argument("--minimo", type=int, default=25, help="bananos esperados (default 25)")
    a = ap.parse_args()

    filas = leer(a.csv)
    falta = {"id_banano", "dias", "valido"} - set(filas[0].keys() if filas else [])
    if falta:
        sys.exit(f"Faltan columnas en {a.csv}: {sorted(falta)}")

    por = defaultdict(lambda: {"tomas": 0, "validas": 0, "dias": set(), "dias_validos": set(), "estados": set()})
    for r in filas:
        b = por[r["id_banano"]]
        d = float(r["dias"])
        ok = r["valido"].strip() == "1"
        b["tomas"] += 1
        b["dias"].add(d)
        b["estados"].add(r.get("estado", "").strip())
        if ok:
            b["validas"] += 1
            b["dias_validos"].add(d)

    lineas = []
    lineas.append(f"# Informe de cobertura del dataset\n")
    lineas.append(f"Archivo: `{a.csv}`. Sesion = (id_banano, dias).\n")
    ids = sorted(por)
    con_valida = [i for i in ids if por[i]["validas"] > 0]
    todos_dias = sorted({d for i in ids for d in por[i]["dias"]})
    lineas.append("## Resumen\n")
    lineas.append(f"- Bananos distintos (IDs): **{len(ids)}** (esperados: {a.minimo}).")
    lineas.append(f"- Bananos con al menos una toma valida (`valido = 1`): **{len(con_valida)}**.")
    lineas.append(f"- Tomas totales: **{len(filas)}**; validas: **{sum(por[i]['validas'] for i in ids)}**.")
    lineas.append(f"- Valores de `dias` presentes: {', '.join(f'{d:g}' for d in todos_dias)}.")
    seguidos = [i for i in ids if len(por[i]["dias"]) >= 2]
    lineas.append(f"- Bananos con seguimiento en 2 o mas dias distintos: **{len(seguidos)}** de {len(ids)}.\n")

    lineas.append("## Detalle por banano\n")
    lineas.append("| ID | Tomas | Validas | Dias cubiertos | Huecos (dias sin sesion) | Estados vistos |")
    lineas.append("|---|---:|---:|---|---|---|")
    for i in ids:
        b = por[i]
        ds = sorted(b["dias"])
        huecos = []
        if len(ds) >= 2:
            d = ds[0]
            while d < ds[-1]:
                d += 1
                if d not in b["dias"] and d < ds[-1]:
                    huecos.append(f"{d:g}")
        lineas.append(
            f"| {i} | {b['tomas']} | {b['validas']} | "
            f"{', '.join(f'{d:g}' for d in ds)} | {', '.join(huecos) or '-'} | "
            f"{', '.join(sorted(s for s in b['estados'] if s)) or '-'} |"
        )
    lineas.append("")

    os.makedirs(os.path.dirname(a.salida) or ".", exist_ok=True)
    with open(a.salida, "w", encoding="utf-8") as f:
        f.write("\n".join(lineas))
    print("\n".join(lineas[:12]))
    print(f"\nInforme escrito en {a.salida}")


if __name__ == "__main__":
    main()
