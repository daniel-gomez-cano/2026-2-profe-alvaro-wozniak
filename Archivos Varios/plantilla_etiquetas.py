#!/usr/bin/env python3
"""
Genera la plantilla de etiquetado: una fila por sesion (id_banano, dias) del
dataset, con 'estado' vacio, para que cada etiquetador la llene por su cuenta.
NO incluye columnas de sensores (el etiquetador no debe ver el COV, RNF16).

Uso (desde PI2/Banano-iot):
    python scripts/plantilla_etiquetas.py NOMBRE_ETIQUETADOR
    -> etiquetas/etiquetador_NOMBRE.csv
"""
import csv
import os
import sys

if len(sys.argv) != 2:
    sys.exit(__doc__)
nombre = sys.argv[1]
fuente = "datasets/dataset_completo.csv"
sesiones = set()
with open(fuente, newline="", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        sesiones.add((r["id_banano"], float(r["dias"])))
os.makedirs("etiquetas", exist_ok=True)
salida = f"etiquetas/etiquetador_{nombre}.csv"
if os.path.exists(salida):
    sys.exit(f"{salida} ya existe; no se sobreescribe.")
with open(salida, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["id_banano", "dias", "estado", "etiquetador", "fecha"])
    for i, d in sorted(sesiones):
        w.writerow([i, f"{d:g}", "", nombre, ""])
print(f"{len(sesiones)} sesiones escritas en {salida}")
