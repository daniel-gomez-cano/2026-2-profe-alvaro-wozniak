import json
from datetime import datetime, timezone

from app import almacen, decision, etapas, reglas, sesiones


def fila(device, t0, tomas=5, r=21000, g=18000, b=4000, c=47000, cov=1.4):
    return dict(device_id=device, t0=t0, tomas=tomas, r=r, g=g, b=b, c=c, cov=cov)


def test_hsv_amarillo_y_verde():
    h, s, v = sesiones.hsv(21000, 18000, 4000, 47000)
    assert 45 < h < 55 and 0.8 < s <= 1 and 0 < v <= 1
    assert sesiones.hsv(10000, 20000, 3000, 40000)[0] > 90


def test_sesiones_unidades_y_velocidades():
    t = int(datetime(2026, 12, 4, 12, tzinfo=timezone.utc).timestamp())
    seg = sesiones.construir([fila("n1", t), fila("n1", t + 6 * 3600, r=19000, cov=1.6)], [], 1)
    ms = sesiones.construir([fila("n1", t * 1000)], [], 1000)
    assert ms["n1"][0]["fecha"] == seg["n1"][0]["fecha"] == "2026-12-04T12:00:00+00:00"
    a, b = seg["n1"]
    assert a["velocidadH"] is None and b["horasDesdeInicio"] == 6.0
    assert b["velocidadCov"] == round((1.6 - 1.4) / 6, 4)


def test_asignar_banano_por_rango():
    cfg = [{"id": "B01", "device_id": "n1", "desde": "2026-12-01T00:00:00+00:00", "hasta": "2026-12-03T00:00:00+00:00"},
           {"id": "B02", "device_id": "n1", "desde": "2026-12-03T00:00:01+00:00", "hasta": None}]
    d = lambda dia: datetime(2026, 12, dia, 12, tzinfo=timezone.utc)
    assert sesiones.asignar_banano("n1", d(2), cfg) == "B01"
    assert sesiones.asignar_banano("n1", d(4), cfg) == "B02"
    assert sesiones.asignar_banano("otro", d(4), cfg) is None
    assert sesiones.asignar_banano("otro", d(4), []) == "otro"


def test_etapas_por_color():
    assert [etapas.etapa_por_color(h) for h in (76, 60, 50, 38)] == [1, 2, 3, 4]


# --- Reglas RF18: (a) transporte, (b) calidad minima, (c) catalogo, y rango de valor (RF16) ---
def test_regla_a_transporte():
    import app.tabla as tb
    t = json.loads(json.dumps(tb.cargar()))
    assert not reglas.aplicar(2, "enviar_lejos", 2900, t)["corregidaPorReglas"]        # vida 5 >= transporte 4
    t["etapas"]["3"]["destinos_permitidos"].append("enviar_lejos")                      # calidad ok, pero vida 3 < 4
    r = reglas.aplicar(3, "enviar_lejos", 2400, t)
    assert r["corregidaPorReglas"] and r["destino"] == "vender_local"
    assert "transporte" in r["motivoCorreccion"]


def test_regla_b_calidad_minima():
    r = reglas.aplicar(4, "vender_local", 1000)
    assert r["corregidaPorReglas"] and r["destino"] == "procesar" and r["valorCopKg"] == 1300
    assert r["decisionOriginal"]["accion"] == "vender_local"


def test_regla_c_catalogo_y_valor():
    r = reglas.aplicar(3, "regalar", 0)
    assert r["corregidaPorReglas"] and r["destino"] == "vender_local"
    r = reglas.aplicar(3, "vender_local", 999999)
    assert r["corregidaPorReglas"] and r["valorCopKg"] == 2400


def sesion(etapa=3, sid="B01-20261204120000"):
    return {"id": sid, "etapa": etapa, "covIndice": 1.5}


def test_decision_llm_valida_se_guarda_y_no_repite():
    llamadas = []
    def falso(tipo, system, user, max_tokens):
        llamadas.append(1)
        return '```json\n{"accion":"vender_local","justificacion":"Quedan 3 días.","confianza":0.8,"valor_estimado_cop":2300}\n```'
    d = decision.con_llm(sesion(sid="S-ok"), falso)
    assert d["destino"] == "vender_local" and d["origenDecision"] == "llm" and d["valorCopKg"] == 2300
    decision.con_llm(sesion(sid="S-ok"), falso)
    assert len(llamadas) == 1


def test_decision_corregida_por_reglas():
    falso = lambda *a: '{"accion":"enviar_lejos","justificacion":"Enviar.","confianza":0.9,"valor_estimado_cop":2000}'
    d = decision.con_llm(sesion(etapa=4, sid="S-cor"), falso)
    assert d["corregidaPorReglas"] and d["destino"] == "procesar" and d["origenDecision"] == "reglas"
    assert d["decisionOriginal"]["accion"] == "enviar_lejos"


def test_decision_esquema_invalido_reintenta_y_falla_sin_destino():
    llamadas = []
    def malo(*a):
        llamadas.append(1); return '{"accion":"regalar","justificacion":"x","confianza":3,"valor_estimado_cop":-1}'
    d = decision.con_llm(sesion(sid="S-mal"), malo)
    assert len(llamadas) == 2 and d["destino"] is None and d["errorDecision"]
    decision.con_llm(sesion(sid="S-mal"), malo)          # en espera: no vuelve a llamar
    assert len(llamadas) == 2
    assert almacen.leer_decision("S-mal") is None


def test_decision_por_tabla_sin_llm():
    d = decision.por_tabla(3)
    assert d["destino"] == "vender_local" and d["confianza"] is None and d["origenDecision"] == "tabla"
