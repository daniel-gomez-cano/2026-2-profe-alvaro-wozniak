"""Línea base v2 (CR-02, 5-dic-2026) del EVM de Bananin.

Mantiene la historia v1 (cortes S1 a S6 del 4-dic) y replanifica desde el 5-dic.
Uso: python evm_v2.py <carpeta_salida>
"""
import csv, json, sys, os
from datetime import date, timedelta

def d(m, dd): return date(2026, m, dd)

# id, nombre, inicio, fin, horas, responsable, estado_v2
V2 = [
 ("A01","Revisar el alcance y decidir sobre el MQ-135",d(10,26),d(10,27),4,"Daniel","aceptada"),
 ("A02","Verificar compras, conexiones, calibración y firmware",d(10,26),d(10,29),14,"Santiago Avalo","aceptada"),
 ("A03","Envío de lecturas por MQTT/TLS al broker (criterio adaptado)",d(10,28),d(12,4),14,"Edward / Santiago Avalo","aceptada"),
 ("A06","Adquirir los bananos e iniciar el seguimiento",d(10,26),d(10,30),4,"Edward","aceptada"),
 ("A07","Captura de 54 bananos y consolidación del dataset (CR-01)",d(11,19),d(12,4),26,"Edward / John","CR-02"),
 ("A08","Acuerdo entre etiquetadores y kappa ponderado",d(11,16),d(12,4),4,"Edward","aceptada"),
 ("A09","Limpieza, variables y particiones por banano",d(11,19),d(12,4),14,"John / Santiago Avalo","aceptada"),
 ("A10","Entrenar y comparar modelos de clasificación",d(11,23),d(12,4),26,"John","aceptada"),
 ("A13","Interfaz: Inicio con el último dato",d(12,3),d(12,4),12,"Santiago Useche","aceptada"),
 ("A14","Interfaz: Historial, filtros y descarga CSV",d(12,3),d(12,4),13,"Santiago Useche","aceptada"),
 ("A19","Despliegue en AWS del receptor y TimescaleDB (nueva, CR-02)",d(12,4),d(12,5),10,"Santiago Avalo","pendiente evidencia en main"),
 ("A04","Prueba de transmisión continua de 7 días en la nube",d(12,6),d(12,12),8,"Santiago Avalo","pendiente"),
 ("A05","Confirmación del bodeguero de la guía de etiquetado",d(12,6),d(12,9),6,"Edward","pendiente"),
 ("A11","Tabla de contexto, compradores, reglas y decisión con LLM",d(12,6),d(12,8),20,"Daniel","pendiente"),
 ("A12","Clasificador exportado, paridad en vivo y opciones de venta en Inicio",d(12,6),d(12,9),10,"John / Santiago Useche","pendiente"),
 ("A20","Backend bananin-api y botón «Medir banano» (nueva, CR-02)",d(12,6),d(12,8),16,"Santiago Useche / Daniel","pendiente"),
 ("A15","Chat con datos almacenados (LLM)",d(12,8),d(12,9),20,"Daniel","pendiente"),
 ("A21","Despliegue de bananin-api y prueba de punta a punta (nueva, CR-02)",d(12,8),d(12,9),8,"Daniel / Santiago Avalo","pendiente"),
 ("A16","Pruebas de integración y aceptación",d(12,10),d(12,12),8,"Santiago Useche / todos","pendiente"),
 ("A17","README, configuración, evidencias y guion de la demo",d(12,10),d(12,15),9,"Santiago Useche / Daniel","pendiente"),
 ("A18","Demostración de punta a punta y entrega (H5)",d(12,16),d(12,16),3,"Todos","pendiente"),
]
BAC2 = sum(a[4] for a in V2)
REB = d(12,5)  # fecha de la replanificación

def frac(a, cut):
    n = (a[3]-a[2]).days+1; e = (cut-a[2]).days+1
    return max(0.0, min(1.0, e/n))

def pv2(cut):
    return sum(frac(a,cut)*a[4] for a in V2)

ACEPT_4DIC = {"A01","A02","A03","A06","A08","A09","A10","A13","A14"}
H = {a[0]: a[4] for a in V2}
EV_4DIC = sum(H[i] for i in ACEPT_4DIC)  # 105

AC_2DIC = 189.0  # KAN-31, horas hasta el 2-dic (3 a 5-dic sin registrar)

def ind(pv, ev, ac, bac=BAC2):
    spi = ev/pv; cpi = ev/ac
    return dict(PV=pv, EV=ev, AC=ac, SV=ev-pv, CV=ev-ac, SPI=spi, CPI=cpi,
                EAC1=bac/cpi, EAC2=ac+(bac-ev), ETC=bac/cpi-ac, VAC=bac-bac/cpi,
                TCPI=(bac-ev)/(bac-ac) if bac > ac else None)

def main(out):
    os.makedirs(out, exist_ok=True)
    pv5 = pv2(REB); pv9 = pv2(d(12,9))
    ev5 = {
        "sin_aprobar_CR02": EV_4DIC,
        "CR02_aprobado": EV_4DIC + H["A07"],
        "CR02_y_A19": EV_4DIC + H["A07"] + H["A19"],
    }
    sprint = ["A05","A11","A12","A20","A15","A21"]
    ev9 = {
        "completo": ev5["CR02_y_A19"] + sum(H[i] for i in sprint),
        "sin_A15_A21": ev5["CR02_y_A19"] + sum(H[i] for i in ["A05","A11","A12","A20"]),
        "solo_A11_A12": ev5["CR02_y_A19"] + H["A11"] + H["A12"],
    }
    res = {"BAC2": BAC2, "PV2_5dic": pv5, "PV2_9dic": pv9,
           "EV2_5dic": ev5, "EV2_9dic": ev9,
           "corte_5dic": {k: ind(pv5, v, AC_2DIC) for k, v in ev5.items()},
           "umbral_AC_9dic": {"verde_CPI>=0.95": ev9["completo"]/0.95, "ambar_CPI>=0.85": ev9["completo"]/0.85},
           "EV_semana_6_9dic_completo": ev9["completo"]-ev5["CR02_y_A19"],
           "PV2_diario": {str(REB+timedelta(i)): round(pv2(REB+timedelta(i)),2) for i in range(12)}}
    with open(os.path.join(out, "resultados_v2.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1, default=str)
    with open(os.path.join(out, "linea_base_v2.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["id","actividad","inicio","fin","horas","responsable","estado_al_5dic"])
        for a in V2: w.writerow([a[0],a[1],a[2],a[3],a[4],a[5],a[6]])
    curva(out, ev9)
    return res

def curva(out, ev9):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt, matplotlib.dates as mdates, matplotlib.ticker
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from calcular_evm import pv as pv1
    dias1 = [d(10,25)+timedelta(i) for i in range(53)]
    cortes = [d(10,25),d(11,1),d(11,8),d(11,15),d(11,22),d(11,29),d(12,2),d(12,4)]
    ev_hist = [0,0,0,4,18,18,22,105]
    ac_hist = [0,23,49,81,113,156,189]
    dias2 = [REB+timedelta(i) for i in range(12)]
    fig, ax = plt.subplots(figsize=(10,5.6))
    ax.plot(dias1, [pv1(x) for x in dias1], color="#9aa5b1", lw=2, ls="--", label="PV línea base v1 (BAC 215 h)")
    ax.plot(dias2, [pv2(x) for x in dias2], color="#1f5fa8", lw=2, label="PV línea base v2 desde el 5-dic (BAC 249 h)")
    ax.plot(cortes, ev_hist, color="#2a9d8f", lw=2, marker="o", ms=5, label="EV real (aceptado)")
    ax.plot(cortes[:-1], ac_hist, color="#c0392b", lw=2, marker="s", ms=5, label="AC real (KAN-31, hasta el 2-dic)")
    ax.plot([d(12,4),REB], [105, 131], color="#2a9d8f", lw=2, ls=":", marker="o", mfc="white", ms=6, markevery=[1])
    ax.plot([REB, d(12,9)], [141, ev9["completo"]], color="#2a9d8f", lw=1.6, ls=":", marker="^", mfc="white", ms=7,
            label="EV proyectado si el sprint se completa")
    ax.annotate("5-dic: 131 h si se aprueba CR-02 (A07)\n141 h si además A19 llega a main", (REB, 131), xytext=(12, -48),
                textcoords="offset points", fontsize=8.2, color="#1d6f65", arrowprops=dict(arrowstyle="-", color="#2a9d8f", lw=0.8))
    ax.annotate(f"9-dic: {ev9['completo']:.0f} h\n(proyección)", (d(12,9), ev9["completo"]), xytext=(10, -42),
                textcoords="offset points", fontsize=8.2, color="#1d6f65", arrowprops=dict(arrowstyle="-", color="#2a9d8f", lw=0.8))
    ax.axvline(REB, color="#555", lw=0.8, ls="-.")
    ax.text(REB, 6, " replanificación\n CR-02 (5-dic)", fontsize=8, color="#555")
    ax.set_ylabel("horas-persona acumuladas"); ax.set_ylim(0, 270)
    MES = {10:"oct",11:"nov",12:"dic"}
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda x, p: (lambda t: f"{t.day}-{MES[t.month]}")(mdates.num2date(x))))
    ax.grid(alpha=0.25)
    ax.spines[["top","right"]].set_visible(False)
    ax.set_title("Bananin — Curva S con línea base v1 y v2 (corte 5-dic-2026)", fontsize=12)
    ax.legend(loc="upper left", fontsize=8.5, frameon=False)
    fig.text(0.01, 0.01, "Puntos huecos = proyección o pendiente de aprobación; no son datos reales. "
             "AC sin las horas del 3 al 5-dic (sin registrar).", fontsize=7.5, color="#555")
    fig.tight_layout(rect=(0,0.03,1,1))
    fig.savefig(os.path.join(out, "curva_S_Bananin_v2.png"), dpi=150)

if __name__ == "__main__":
    r = main(sys.argv[1] if len(sys.argv) > 1 else ".")
    print(json.dumps({k: r[k] for k in ["BAC2","PV2_5dic","PV2_9dic","EV2_5dic","EV2_9dic","umbral_AC_9dic","EV_semana_6_9dic_completo"]}, indent=1, default=str))
    for k, v in r["corte_5dic"].items():
        print(k, {a: (round(b,2) if isinstance(b,float) else b) for a, b in v.items()})
