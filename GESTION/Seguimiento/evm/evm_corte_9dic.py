"""Cortes S6 (6-dic) y S7 (9-dic) del EVM de Bananin con la línea base v2 (CR-02).

Usa la línea base v2 de evm_v2.py y dos archivos de datos reales:
  datos/aceptaciones_v2.csv  id,fecha_aceptacion,evidencia   (actividades aceptadas desde el 5-dic, regla 0/100)
  datos/horas_reales_v2.csv  persona,fecha,horas             (horas por persona y día del 3 al 9-dic, KAN-60)
Las aceptaciones hasta el 4-dic y las horas hasta el 2-dic son las de la línea base v1 (EV 105 h, AC 189 h).

Uso:  python evm_corte_9dic.py <carpeta_salida>
Salida: resultados_9dic.json y curva_S_Bananin_9dic.png
"""
import csv
import json
import os
import sys
from datetime import date, datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from evm_v2 import V2, BAC2, EV_4DIC, AC_2DIC, H, pv2, ind, d  # noqa: E402

DATOS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "datos")
CORTES = [("S6 cierre (6-dic)", d(12, 6)), ("S7 parcial (9-dic)", d(12, 9))]


def leer_aceptaciones():
    with open(os.path.join(DATOS, "aceptaciones_v2.csv"), encoding="utf-8") as f:
        filas = {r["id"]: datetime.strptime(r["fecha_aceptacion"], "%Y-%m-%d").date() for r in csv.DictReader(f)}
    assert set(filas) <= set(H), f"actividades desconocidas: {set(filas) - set(H)}"
    return filas


def leer_horas():
    por_dia, por_persona = {}, {}
    with open(os.path.join(DATOS, "horas_reales_v2.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            dia = datetime.strptime(r["fecha"], "%Y-%m-%d").date()
            por_dia[dia] = por_dia.get(dia, 0.0) + float(r["horas"])
            por_persona[r["persona"]] = por_persona.get(r["persona"], 0.0) + float(r["horas"])
    return por_dia, por_persona


def ev(corte, acep):
    return EV_4DIC + sum(H[i] for i, f in acep.items() if f <= corte)


def ac(corte, por_dia):
    return AC_2DIC + sum(h for dia, h in por_dia.items() if dia <= corte)


def rag(x):
    return "verde" if x >= 0.95 else ("ambar" if x >= 0.85 else "rojo")


def main(out):
    acep = leer_aceptaciones()
    por_dia, por_persona = leer_horas()
    res = {"BAC2": BAC2, "aceptaciones_v2": {k: str(v) for k, v in acep.items()},
           "horas_3_9dic_total": round(sum(por_dia.values()), 2),
           "horas_3_9dic_por_persona": por_persona,
           "horas_por_dia": {str(k): v for k, v in sorted(por_dia.items())},
           "cortes": {}}
    for nombre, c in CORTES:
        r = ind(round(pv2(c), 1), ev(c, acep), round(ac(c, por_dia), 1))
        r["EAC_sobre_BAC_pct"] = r["EAC1"] / BAC2 * 100 - 100
        r["TCPI_EAC"] = (BAC2 - r["EV"]) / (r["EAC1"] - r["AC"])
        r["RAG"] = {"SPI": rag(r["SPI"]), "CPI": rag(r["CPI"])}
        # identidades
        assert abs(r["SV"] - (r["EV"] - r["PV"])) < 1e-9 and abs(r["CV"] - (r["EV"] - r["AC"])) < 1e-9
        assert abs(r["EAC1"] * r["CPI"] - BAC2) < 1e-6
        res["cortes"][nombre] = {"fecha": str(c), **r}
    # semana 6-9 dic
    ev_sem = ev(d(12, 9), acep) - ev(d(12, 5), acep)
    ac_sem = sum(h for dia, h in por_dia.items() if dia >= d(12, 6))
    res["semana_6_9dic"] = {"EV": ev_sem, "AC": ac_sem, "CPI_semana": ev_sem / ac_sem}
    res["pendiente"] = {i: H[i] for i in H if i not in acep and i not in
                        {"A01", "A02", "A03", "A06", "A08", "A09", "A10", "A13", "A14"}}
    res["AC_5dic_real"] = ac(d(12, 5), por_dia)
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "resultados_9dic.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    curva(out, acep, por_dia)
    return res


def curva(out, acep, por_dia):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.dates as mdates
    import matplotlib.pyplot as plt
    import matplotlib.ticker
    from calcular_evm import pv as pv1

    dias1 = [d(10, 25) + timedelta(i) for i in range(41)]  # v1 hasta el 4-dic
    dias2 = [d(12, 5) + timedelta(i) for i in range(12)]
    cortes_v1 = [d(10, 25), d(11, 1), d(11, 8), d(11, 15), d(11, 22), d(11, 29), d(12, 2), d(12, 4)]
    ev_v1 = [0, 0, 0, 4, 18, 18, 22, 105]
    dias_ev = [d(12, 4) + timedelta(i) for i in range(6)]
    ac_v1 = [0, 23, 49, 81, 113, 156, 189]
    dias_ac = [d(12, 2) + timedelta(i) for i in range(8)]

    fig, ax = plt.subplots(figsize=(10, 5.8))
    ax.plot(dias1, [pv1(x) for x in dias1], color="#9aa5b1", lw=1.8, ls="--", label="PV línea base v1 (BAC 215 h), hasta el 4-dic")
    ax.plot(dias2, [pv2(x) for x in dias2], color="#1f5fa8", lw=2.2, label="PV línea base v2 desde el 5-dic (BAC 249 h)")
    ax.plot(cortes_v1, ev_v1, color="#2a9d8f", lw=2.2, marker="o", ms=5, label="EV real (aceptado, regla 0/100)")
    ax.step(dias_ev, [ev(x, acep) for x in dias_ev], where="post", color="#2a9d8f", lw=2.2)
    ax.plot(dias_ev[2:], [ev(x, acep) for x in dias_ev[2:]], "o", color="#2a9d8f", ms=5)
    ax.plot(cortes_v1[:-1], ac_v1, color="#c0392b", lw=2.2, marker="s", ms=5, label="AC real (horas KAN-31 y KAN-60)")
    ax.plot(dias_ac, [ac(x, por_dia) for x in dias_ac], color="#c0392b", lw=2.2, marker="s", ms=3.5)
    for x, y, txt, dy in [(d(12, 9), ev(d(12, 9), acep), "EV 221", -30), (d(12, 9), ac(d(12, 9), por_dia), "AC 237,7", 14),
                          (d(12, 9), pv2(d(12, 9)), "PV 225,6", -2)]:
        ax.annotate(txt, (x, y), xytext=(16, dy), textcoords="offset points", fontsize=8.5,
                    arrowprops=dict(arrowstyle="-", color="#777", lw=0.7))
    ax.axvline(d(12, 5), color="#555", lw=0.8, ls="-.")
    ax.text(d(12, 5), 6, " replanificación\n CR-02 (5-dic)", fontsize=8, color="#555")
    ax.axvline(d(12, 9), color="#555", lw=0.6, ls=":")
    ax.set_ylabel("horas-persona acumuladas")
    ax.set_ylim(0, 270)
    mes = {10: "oct", 11: "nov", 12: "dic"}
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(
        lambda x, p: (lambda t: f"{t.day}-{mes[t.month]}")(mdates.num2date(x))))
    ax.grid(alpha=0.25)
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_title("Bananin — Curva S con línea base v1 y v2 (corte 9-dic-2026)", fontsize=12)
    ax.legend(loc="upper left", fontsize=8.5, frameon=False)
    fig.text(0.01, 0.01, "Todos los puntos son datos reales. Del 2 al 9-dic el AC se suma por día (KAN-60); "
             "el EV sube el día en que se mezcla el PR que acepta cada actividad.", fontsize=7.5, color="#555")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(os.path.join(out, "curva_S_Bananin_9dic.png"), dpi=150)


if __name__ == "__main__":
    r = main(sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__)))
    for k, v in r["cortes"].items():
        print(k, {a: (round(b, 2) if isinstance(b, float) else b) for a, b in v.items()})
    print("semana 6-9 dic", {k: round(v, 2) for k, v in r["semana_6_9dic"].items()})
    print("horas 3-9 dic", r["horas_3_9dic_total"], r["horas_3_9dic_por_persona"])
    print("AC 5-dic real", r["AC_5dic_real"], "pendiente", r["pendiente"])
