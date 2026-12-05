#!/usr/bin/env python3
"""Calculo reproducible del seguimiento EVM de Bananin.

Lee dos archivos de datos reales del equipo y recalcula TODO lo que aparece en
`Seguimiento_EVM_Bananin.md` (PV, EV, AC, SV, CV, SPI, CPI, EAC, ETC, VAC, TCPI,
semaforos) y la curva S. Nada se escribe a mano en las tablas del documento.

  datos/aceptaciones.csv  id,fecha_aceptacion,evidencia
                          Una fila por actividad TERMINADA Y ACEPTADA (regla 0/100).
  datos/horas_reales.csv  persona,semana,horas
                          semana en S1..S5, S6P (30-nov a 2-dic) y S6B (3 a 4-dic, opcional:
                          si no hay filas S6B el corte del 4-dic se marca con AC provisional).

Uso:  python3 calcular_evm.py --datos datos --salida .
Salida: resultados.json y curva_S_Bananin.png en la carpeta --salida.
"""
import argparse
import csv
import json
import os
from datetime import date, datetime, timedelta

Y = 2026


def d(m, dd):
    return date(Y, m, dd)


# --- Linea base (BAC = 215 horas-persona) ----------------------------------
# id, nombre, inicio, fin, horas, paquete de la EDT
ACT = [
    ("A01", "Revisar el alcance y decidir sobre el MQ-135", d(10, 26), d(10, 27), 4, "2.1.1"),
    ("A02", "Verificar compras, conexiones, calibración y firmware", d(10, 26), d(10, 29), 14, "2.1.1"),
    ("A03", "Validar envío al backend, sesiones y desconexiones", d(10, 28), d(11, 1), 14, "2.1.1"),
    ("A04", "Prueba de transmisión continua de 7 días", d(10, 26), d(11, 1), 8, "2.1.1"),
    ("A05", "Protocolo y guía visual de etiquetado E1–E4", d(10, 26), d(10, 29), 6, "2.1.2"),
    ("A06", "Adquirir los 25 bananos e iniciar el seguimiento", d(10, 26), d(10, 30), 4, "2.1.2"),
    ("A07.1", "Sesiones y revisión de datos, tramo 1 (30-oct → 8-nov)", d(10, 30), d(11, 8), 13, "2.1.2"),
    ("A07.2", "Sesiones y revisión de datos, tramo 2 (9 → 15-nov)", d(11, 9), d(11, 15), 9, "2.1.2"),
    ("A07.3", "Completar el seguimiento y cerrar el dataset (16 → 18-nov)", d(11, 16), d(11, 18), 4, "2.1.2"),
    ("A08", "Acuerdo entre etiquetadores y kappa ponderado", d(11, 16), d(11, 18), 4, "2.1.2"),
    ("A09", "Limpiar datos, variables y particiones por banano", d(11, 19), d(11, 22), 14, "2.1.2"),
    ("A10", "Entrenar y comparar dos modelos", d(11, 23), d(11, 27), 26, "2.1.2"),
    ("A11", "Tabla de contexto, LLM y reglas", d(11, 19), d(11, 30), 20, "2.2.1"),
    ("A12", "Integrar clasificador y decisión comercial (H4)", d(11, 28), d(12, 2), 10, "2.2.1"),
    ("A13", "Dashboard y vista del último dato", d(12, 3), d(12, 6), 12, "2.1.3 / 2.2.2"),
    ("A14", "Historial, filtros y descarga PDF/CSV", d(12, 3), d(12, 8), 13, "1"),
    ("A15", "Chatbot y consultas sobre datos almacenados", d(12, 5), d(12, 9), 20, "3"),
    ("A16", "Pruebas de integración y aceptación", d(12, 10), d(12, 12), 8, "0"),
    ("A17", "README, configuración, evidencias y demostración", d(12, 10), d(12, 15), 9, "0"),
    ("A18", "Demostración de punta a punta y entrega (H5)", d(12, 16), d(12, 16), 3, "0"),
]
BAC = 215.0
# Semanas de la linea base (corte = domingo; S8 = entrega)
SEMANAS_BASE = [("S0", d(10, 25)), ("S1", d(11, 1)), ("S2", d(11, 8)), ("S3", d(11, 15)),
                ("S4", d(11, 22)), ("S5", d(11, 29)), ("S6", d(12, 6)), ("S7", d(12, 13)),
                ("S8", d(12, 16))]
# Cortes reportados (el ultimo es parcial: hasta el dia de la entrega)
CORTES = [("S1", d(11, 1), "S1"), ("S2", d(11, 8), "S2"), ("S3", d(11, 15), "S3"),
          ("S4", d(11, 22), "S4"), ("S5", d(11, 29), "S5"), ("S6p", d(12, 2), "S6P"), ("S6b", d(12, 4), "S6B")]


def frac(a, corte):
    _, _, ini, fin, _, _ = a
    n = (fin - ini).days + 1
    e = (corte - ini).days + 1
    return max(0.0, min(1.0, e / n))


def pv(corte):
    return sum(frac(a, corte) * a[4] for a in ACT)


def rag_indice(x):
    if x is None:
        return "n/a"
    return "verde" if x >= 0.95 else ("ambar" if x >= 0.85 else "rojo")


def rag_tcpi(x):
    if x is None:
        return "n/a"
    return "verde" if x <= 1.0 else ("ambar" if x <= 1.2 else "rojo")


def leer_aceptaciones(ruta):
    acep = {}
    with open(ruta, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            acep[r["id"].strip()] = (datetime.strptime(r["fecha_aceptacion"].strip(), "%Y-%m-%d").date(),
                                     r["evidencia"].strip())
    ids = {a[0] for a in ACT}
    assert set(acep) <= ids, f"actividades desconocidas: {set(acep) - ids}"
    return acep


def leer_horas(ruta):
    h = {}
    with open(ruta, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            h.setdefault(r["semana"].strip(), {})
            h[r["semana"].strip()][r["persona"].strip()] = float(r["horas"])
    return h


def calcular(datos):
    acep = leer_aceptaciones(os.path.join(datos, "aceptaciones.csv"))
    horas = leer_horas(os.path.join(datos, "horas_reales.csv"))
    horas_act = {a[0]: a[4] for a in ACT}
    filas = []
    ev_ac_prev = 0.0
    ac_ac_prev = 0.0
    pv_prev = 0.0
    ev_prev = 0.0
    for nombre, corte, clave in CORTES:
        pv_acum = pv(corte)
        ev_acum = sum(horas_act[i] for i, (fa, _) in acep.items() if fa <= corte)
        sem_horas = horas.get(clave, {})
        ac_incompleto = clave not in horas   # corte sin horas reportadas: el AC es solo un minimo
        ac_sem = sum(sem_horas.values())
        ac_acum = ac_ac_prev + ac_sem
        sv = ev_acum - pv_acum
        cv = ev_acum - ac_acum
        spi = ev_acum / pv_acum
        cpi = ev_acum / ac_acum if ac_acum > 0 else None
        eac1 = BAC / cpi if cpi else None
        eac2 = ac_acum + (BAC - ev_acum)
        eac3 = ac_acum + (BAC - ev_acum) / (cpi * spi) if (cpi and spi) else None
        etc1 = eac1 - ac_acum if eac1 is not None else None
        vac1 = BAC - eac1 if eac1 is not None else None
        tcpi = (BAC - ev_acum) / (BAC - ac_acum)
        fila = dict(corte=nombre, fecha=corte.isoformat(), pv_sem=pv_acum - pv_prev, pv=pv_acum,
                    ev_sem=ev_acum - ev_prev, ev=ev_acum, ac_sem=ac_sem, ac=ac_acum,
                    sv=sv, cv=cv, spi=spi, cpi=cpi, eac1=eac1, eac2=eac2, eac3=eac3,
                    etc1=etc1, vac1=vac1, etc2=eac2 - ac_acum, vac2=BAC - eac2, tcpi=tcpi,
                    rag_spi=rag_indice(spi), rag_cpi=rag_indice(cpi), rag_tcpi=rag_tcpi(tcpi),
                    personas=sem_horas, ac_incompleto=ac_incompleto,
                    aceptadas=sorted([i for i, (fa, _) in acep.items() if fa <= corte]))
        # --- autocomprobaciones de las identidades ---
        assert abs(fila["sv"] - (fila["ev"] - fila["pv"])) < 1e-9
        assert abs(fila["cv"] - (fila["ev"] - fila["ac"])) < 1e-9
        assert fila["ev"] <= BAC + 1e-9 and fila["pv"] <= BAC + 1e-9
        if cpi:
            assert abs(fila["eac1"] * cpi - BAC) < 1e-6
            assert abs(fila["etc1"] - (fila["eac1"] - fila["ac"])) < 1e-9
        filas.append(fila)
        ac_ac_prev, pv_prev, ev_prev = ac_acum, pv_acum, ev_acum
    # PV de la linea base por semana (completo, S0..S8)
    base = []
    prev = 0.0
    for s, c in SEMANAS_BASE:
        p = pv(c)
        base.append(dict(semana=s, fecha=c.isoformat(), pv_sem=p - prev, pv=p, pct=p / BAC * 100))
        prev = p
    assert abs(base[-1]["pv"] - BAC) < 1e-9, "el PV final debe ser el BAC"
    assert abs(sum(a[4] for a in ACT) - BAC) < 1e-9
    return dict(bac=BAC, base=base, cortes=filas,
                aceptaciones={k: (v[0].isoformat(), v[1]) for k, v in acep.items()},
                horas_por_persona={s: v for s, v in horas.items()})


def curva(res, salida):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import matplotlib.dates as mdates

    azul, naranja, aqua = "#257de0", "#f47230", "#00b894"
    tinta, gris = "#191919", "#666666"
    fig, ax = plt.subplots(figsize=(10, 5.6), dpi=140)
    ini, fin = d(10, 25), d(12, 16)
    dias = [ini + timedelta(days=i) for i in range((fin - ini).days + 1)]
    ax.plot(dias, [pv(x) for x in dias], color=azul, lw=2, label="PV acumulado (plan)")
    # EV: escalon (regla 0/100) segun fechas de aceptacion
    acep = {k: (datetime.strptime(v[0], "%Y-%m-%d").date()) for k, v in res["aceptaciones"].items()}
    horas_act = {a[0]: a[4] for a in ACT}
    ultimo = res["cortes"][-1]
    hoy = datetime.strptime(ultimo["fecha"], "%Y-%m-%d").date()
    xs = [x for x in dias if x <= hoy]
    ev_ = [sum(horas_act[i] for i, fa in acep.items() if fa <= x) for x in xs]
    ax.step(xs, ev_, where="post", color=naranja, lw=2, label="EV acumulado (0/100)")
    cx = [d(10, 25)] + [datetime.strptime(c["fecha"], "%Y-%m-%d").date() for c in res["cortes"]]
    ax.plot(cx[1:], [c["ev"] for c in res["cortes"]], "o", color=naranja, ms=7, mec="white", mew=1.5)
    ac_y = [0.0] + [c["ac"] for c in res["cortes"]]
    ax.plot(cx, ac_y, color=aqua, lw=2, ls="--", marker="s", ms=7, mec="white", mew=1.5,
            label="AC acumulado (horas reportadas)")
    if ultimo.get("ac_incompleto"):
        ax.plot(cx[-1], ac_y[-1], "s", ms=7, mfc="white", mec=aqua, mew=1.5)
    ax.axhline(BAC, color=gris, lw=1, ls=":")
    ax.text(d(11, 24), BAC + 3, "BAC = 215 h", color=gris, fontsize=9)
    ax.axvline(hoy, color=gris, lw=1, ls=":")
    ax.text(hoy + timedelta(days=0.5), BAC * 0.20, f"corte {hoy.day}-dic", color=gris, fontsize=9)
    # etiquetas directas al final de cada serie
    ax.annotate(f"PV {pv(fin):.0f} h", (fin, pv(fin)), xytext=(6, 0), textcoords="offset points",
                color=tinta, fontsize=9, va="center")
    ax.annotate(f"PV {ultimo['pv']:.0f} h", (hoy, ultimo["pv"]), xytext=(-8, 8), textcoords="offset points",
                color=azul, fontsize=9, ha="right", fontweight="bold")
    _ast = "≥ " if ultimo.get("ac_incompleto") else ""
    ax.annotate(f"AC {_ast}{ultimo['ac']:.0f} h" + ("*" if _ast else ""), (hoy, ultimo["ac"]), xytext=(9, 0),
                textcoords="offset points", color="#007a63", fontsize=9, ha="left", va="center", fontweight="bold")
    ax.annotate(f"EV {ultimo['ev']:.0f} h", (hoy, ultimo["ev"]), xytext=(9, 0),
                textcoords="offset points", color="#c24d12", fontsize=9, ha="left", va="center", fontweight="bold")
    ax.set_xlim(ini, fin + timedelta(days=4))
    ax.set_ylim(0, max(BAC, max(ac_y)) * 1.12)
    ax.xaxis.set_major_locator(mdates.WeekdayLocator(byweekday=mdates.SU))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%d-%b"))
    ax.set_xlabel("Fecha de corte (domingos) - 2026", color=gris)
    ax.set_ylabel("Horas-persona acumuladas", color=gris)
    ax.set_title("Bananin - Curva S: PV, EV y AC acumulados", loc="left", color=tinta, fontsize=13)
    ax.grid(True, color="#e6e6e6", lw=0.8)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.tick_params(colors=gris, labelsize=9)
    ax.legend(loc="upper left", frameon=False, fontsize=9, bbox_to_anchor=(0.0, 1.0))
    if ultimo.get("ac_incompleto"):
        fig.text(0.012, 0.012, "* AC sin las horas del 3 y 4-dic (aún no registradas en KAN-31): el AC real es mayor.",
                 fontsize=8, color=gris)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    ruta = os.path.join(salida, "curva_S_Bananin.png")
    fig.savefig(ruta)
    plt.close(fig)
    return ruta


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--datos", default="datos")
    ap.add_argument("--salida", default=".")
    a = ap.parse_args()
    res = calcular(a.datos)
    os.makedirs(a.salida, exist_ok=True)
    with open(os.path.join(a.salida, "resultados.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1, default=str)
    print("PNG:", curva(res, a.salida))
    for c in res["cortes"]:
        cpi = "n/d" if c["cpi"] is None else f"{c['cpi']:.2f}"
        print(f"{c['corte']:>3} {c['fecha']} PV={c['pv']:6.1f} EV={c['ev']:5.1f} AC={c['ac']:6.1f} "
              f"SPI={c['spi']:.2f} CPI={cpi} TCPI={c['tcpi']:.2f} {c['rag_spi']}/{c['rag_cpi']}")
