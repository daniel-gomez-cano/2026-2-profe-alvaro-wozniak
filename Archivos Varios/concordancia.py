#!/usr/bin/env python3
"""
Concordancia entre dos etiquetadores (A08, RF09, RNF04).

Compara dos CSV de etiquetas (uno por etiquetador) con las columnas:
    id_banano, dias, estado, etiquetador, fecha
La sesion es la pareja (id_banano, dias). 'estado' es la etapa E1-E4 (1 a 4).

Calcula:
  - % de sesiones con la misma etapa
  - % de sesiones con diferencia <= 1 etapa (meta RNF04: >= 90 %)
  - kappa ponderado cuadratico (escala ordinal; se reporta, sin umbral)
  - matriz de confusion

Uso (desde PI2/Banano-iot):
    python scripts/concordancia.py etiquetas/etiquetador_A.csv etiquetas/etiquetador_B.csv
    python scripts/concordancia.py A.csv B.csv -o informes/concordancia.md

Solo usa la libreria estandar de Python.
"""
import argparse
import csv
import os
import sys

ETAPAS = [1, 2, 3, 4]


def leer(ruta):
    with open(ruta, newline="", encoding="utf-8") as f:
        filas = list(csv.DictReader(f))
    falta = {"id_banano", "dias", "estado"} - set(filas[0].keys() if filas else [])
    if falta:
        sys.exit(f"Faltan columnas en {ruta}: {sorted(falta)}")
    etiquetas, invalidas, duplicadas = {}, [], []
    quien = set()
    for r in filas:
        clave = (r["id_banano"].strip(), float(r["dias"]))
        e = r["estado"].strip()
        if r.get("etiquetador", "").strip():
            quien.add(r["etiquetador"].strip())
        if e == "":
            continue  # sesion sin etiquetar
        if not e.isdigit() or int(e) not in ETAPAS:
            invalidas.append((clave, e))
            continue
        if clave in etiquetas:
            duplicadas.append(clave)
        etiquetas[clave] = int(e)
    total = len({(r["id_banano"].strip(), float(r["dias"])) for r in filas})
    return etiquetas, total, invalidas, duplicadas, quien


def kappa_cuadratico(pares, k=len(ETAPAS)):
    n = len(pares)
    O = [[0] * k for _ in range(k)]
    for a, b in pares:
        O[a - 1][b - 1] += 1
    fa = [sum(O[i]) for i in range(k)]
    fb = [sum(O[i][j] for i in range(k)) for j in range(k)]
    num = den = 0.0
    for i in range(k):
        for j in range(k):
            w = ((i - j) ** 2) / ((k - 1) ** 2)
            num += w * O[i][j]
            den += w * fa[i] * fb[j] / n
    if den == 0:
        return float("nan"), O
    return 1 - num / den, O


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("etiquetador_a")
    ap.add_argument("etiquetador_b")
    ap.add_argument("-o", "--salida", default="informes/concordancia.md")
    ap.add_argument("--umbral", type=float, default=90.0, help="meta de %% con diferencia <= 1 (RNF04)")
    a = ap.parse_args()

    ea, ta, inv_a, dup_a, qa = leer(a.etiquetador_a)
    eb, tb, inv_b, dup_b, qb = leer(a.etiquetador_b)
    comunes = sorted(set(ea) & set(eb))
    todas = set(ea) | set(eb)
    if not comunes:
        sys.exit("No hay sesiones etiquetadas por ambos etiquetadores.")

    pares = [(ea[c], eb[c]) for c in comunes]
    n = len(pares)
    exacto = 100 * sum(x == y for x, y in pares) / n
    pm1 = 100 * sum(abs(x - y) <= 1 for x, y in pares) / n
    kappa, O = kappa_cuadratico(pares)
    cobertura = 100 * n / max(len(todas), 1)

    L = ["# Informe de concordancia entre etiquetadores\n"]
    L.append(f"- Etiquetador A: `{a.etiquetador_a}` ({', '.join(sorted(qa)) or 'sin nombre'}); B: `{a.etiquetador_b}` ({', '.join(sorted(qb)) or 'sin nombre'}).")
    L.append(f"- Sesiones etiquetadas por ambos: **{n}** de {len(todas)} vistas en cualquiera de los dos ({cobertura:.1f} %).")
    L.append(f"- Acuerdo exacto: **{exacto:.1f} %**.")
    L.append(f"- Diferencia <= 1 etapa: **{pm1:.1f} %** (meta >= {a.umbral:g} %: {'CUMPLE' if pm1 >= a.umbral else 'NO CUMPLE'}).")
    L.append(f"- Kappa ponderado cuadratico: **{kappa:.3f}** (se reporta, sin umbral).\n")
    L.append("## Matriz de confusion (filas = A, columnas = B)\n")
    L.append("| A \\ B | E1 | E2 | E3 | E4 |\n|---|---:|---:|---:|---:|")
    for i, fila in enumerate(O):
        L.append(f"| E{i+1} | " + " | ".join(str(x) for x in fila) + " |")
    avisos = []
    if cobertura < 100:
        avisos.append(f"Solo {cobertura:.1f} % de las sesiones tiene etiqueta de ambos (RF07 pide 100 %).")
    for nom, inv, dup in (("A", inv_a, dup_a), ("B", inv_b, dup_b)):
        if inv:
            avisos.append(f"Etiquetador {nom}: {len(inv)} etiquetas fuera de 1-4 ignoradas.")
        if dup:
            avisos.append(f"Etiquetador {nom}: {len(dup)} sesiones repetidas (se uso la ultima).")
    if avisos:
        L.append("\n## Avisos\n")
        L += [f"- {x}" for x in avisos]

    os.makedirs(os.path.dirname(a.salida) or ".", exist_ok=True)
    with open(a.salida, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))
    print(f"\nInforme escrito en {a.salida}")


if __name__ == "__main__":
    main()
