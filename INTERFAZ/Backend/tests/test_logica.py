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
    assert [etapas.etapa_por_color(h) for h in (60, 50, 46, 38)] == [1, 2, 3, 4]


# --- Reglas RF18: (a) transporte y margen, (b) etapa del canal, (c) catálogo ---
def test_opciones_por_etapa():
    from app import tabla
    canales = lambda e: {o["canal"] for o in tabla.opciones(e)}
    assert "nacional_otra_ciudad" in canales(1) and "nacional_otra_ciudad" not in canales(3)
    assert canales(4) >= {"plaza_mercado", "industria_alimentos", "banco_alimentos"}
    assert all(o["accion"] in tabla.CATALOGO for e in (1, 2, 3, 4) for o in tabla.opciones(e))


def test_regla_a_transporte():
    import app.tabla as tb
    t = json.loads(json.dumps(tb.cargar()))
    assert not reglas.aplicar(2, "enviar_lejos", "nacional_otra_ciudad", t)["corregidaPorReglas"]   # vida 5 >= 2 + 1
    t["canales"]["nacional_otra_ciudad"]["etapas"].append(3)                                         # etapa ok, pero vida 3 < 2 + 1 + ...
    t["canales"]["nacional_otra_ciudad"]["transporte_dias"] = 3
    r = reglas.aplicar(3, "enviar_lejos", "nacional_otra_ciudad", t)
    assert r["corregidaPorReglas"] and r["destino"] == "vender_local" and "transporte" in r["motivoCorreccion"]


def test_regla_b_etapa_del_canal():
    r = reglas.aplicar(4, "enviar_lejos", "nacional_otra_ciudad")
    assert r["corregidaPorReglas"] and r["canal"] == "industria_alimentos" and r["destino"] == "procesar"
    assert r["decisionOriginal"] == {"accion": "enviar_lejos", "canal": "nacional_otra_ciudad"}


def test_regla_c_catalogo_y_canal_de_otra_accion():
    assert reglas.aplicar(3, "regalar", "mayorista")["corregidaPorReglas"]
    assert reglas.aplicar(3, "vender_local", "exportacion")["corregidaPorReglas"]
    r = reglas.aplicar(3, "procesar", "mayorista")
    assert r["corregidaPorReglas"] and "no corresponde" in r["motivoCorreccion"]


def test_precio_y_compradores_salen_de_la_tabla():
    from app import tabla
    assert tabla.precio(2, "mayorista") == 1900
    c = tabla.compradores("plaza_mercado")
    assert c[0]["ciudad"] == "Tuluá" and len(c) <= 3
    assert tabla.compradores("compost_animal") == []


def sesion(etapa=3, sid="B01-20261204120000"):
    return {"id": sid, "etapa": etapa, "covIndice": 1.5}


def test_decision_llm_valida_se_guarda_y_no_repite():
    llamadas = []
    def falso(tipo, system, user, max_tokens, json_mode=False):
        llamadas.append(json_mode)
        assert "opciones_permitidas" in user
        return '```json\n{"accion":"vender_local","canal":"plaza_mercado","justificacion":"Quedan 3 días.","confianza":0.8}\n```'
    d = decision.con_llm(sesion(sid="S-ok"), falso)
    assert d["destino"] == "vender_local" and d["canal"] == "plaza_mercado" and d["origenDecision"] == "llm"
    assert d["valorCopKg"] == 1450 and d["vidaUtilRango"] == [2, 4] and d["compradores"][0]["ciudad"] == "Tuluá"
    decision.con_llm(sesion(sid="S-ok"), falso)
    assert llamadas == [True]


def test_decision_corregida_por_reglas():
    falso = lambda *a, **k: '{"accion":"enviar_lejos","canal":"nacional_otra_ciudad","justificacion":"Enviar.","confianza":0.9}'
    d = decision.con_llm(sesion(etapa=4, sid="S-cor"), falso)
    assert d["corregidaPorReglas"] and d["destino"] == "procesar" and d["origenDecision"] == "reglas"
    assert d["decisionOriginal"]["accion"] == "enviar_lejos"


def test_decision_esquema_invalido_reintenta_y_falla_sin_destino():
    llamadas = []
    def malo(*a, **k):
        llamadas.append(1); return '{"accion":"regalar","canal":"x","justificacion":"x","confianza":3}'
    d = decision.con_llm(sesion(sid="S-mal"), malo)
    assert len(llamadas) == 2 and d["destino"] is None and d["errorDecision"]
    decision.con_llm(sesion(sid="S-mal"), malo)          # en espera: no vuelve a llamar
    assert len(llamadas) == 2
    assert almacen.leer_decision("S-mal") is None


def test_decision_por_tabla_sin_llm():
    d = decision.por_tabla(3)
    assert d["destino"] == "vender_local" and d["canal"] == "plaza_mercado" and d["confianza"] is None
    assert d["origenDecision"] == "tabla" and d["valorCopKg"] == 1450


# --- Fuente simulada y chat ---
def test_simulador_usa_lecturas_reales():
    from app import simulador
    g = simulador.grupos()
    assert len(g) >= 50 and all(1 <= x["etapaReal"] <= 4 for x in g.values())
    datos = simulador.cargar([])
    assert len(datos[simulador.SERIE]) == 8 and all(s["simulada"] for s in datos[simulador.SERIE])
    m = [{"banano": "R 211", "fila_sim": next(iter(g)), "desde": 1796600000.0}]
    assert len(simulador.cargar(m)["R 211"]) == 1


def test_chat_contexto_explica_descartes():
    from app import chat
    s = {**sesion(etapa=3), **decision.por_tabla(3), "fecha": "2026-12-07T10:00:00+00:00", "h": 45.0}
    ctx = chat.contexto("B01", [s])
    assert ctx["canales_descartados"] and any("vida útil" in m or "etapa" in m for m in ctx["canales_descartados"].values())
    vistos = []
    r = chat.responder("B01", "¿por qué no a Bogotá?", [s], lambda *a, **k: vistos.append(a[2]) or "Porque no alcanza.")
    assert r == "Porque no alcanza." and "canales_descartados" in vistos[0]


def test_llm_reintenta_si_el_proveedor_esta_saturado(monkeypatch):
    from app import llm
    vistos = []
    def prov(system, user, max_tokens, json_mode, modelo):
        vistos.append(modelo)
        if len(vistos) < 4:
            raise RuntimeError("503 UNAVAILABLE. This model is currently experiencing high demand")
        return "ok", 10, 2
    monkeypatch.setattr(llm, "_gemini", prov)
    monkeypatch.setattr(llm, "ESPERAS_SEG", (0, 0))
    monkeypatch.setattr(llm.settings.__class__, "api_key_llm", property(lambda s: "x"))
    assert llm.llamar("decision", "s", "u") == "ok"
    assert vistos[:3] == [llm.settings.gemini_modelo] * 3 and vistos[3] == llm.settings.gemini_modelo_respaldo
    def roto(*a):
        raise ValueError("400 INVALID_ARGUMENT")
    monkeypatch.setattr(llm, "_gemini", roto)
    try:
        llm.llamar("decision", "s", "u"); assert False
    except ValueError:
        pass


def test_clasificador_modelo_y_variables_como_el_cuaderno():
    from app import simulador, variables
    v = variables.de_zonas([{"R": .3, "G": .2, "B": .1, "H": 350.0, "S": .5}, {"R": .2, "G": .3, "B": .1, "H": 60.0, "S": .6}], 50.0)
    assert round(v["r_prom"], 3) == round((.5 + 1 / 3) / 2, 3) and v["H_prom"] == 25.0   # 350° pasa a -10°
    g = next(iter(simulador.grupos().values()))
    r = etapas.clasificar({"variablesModelo": g["variables"], "h": 50})
    assert r["clasificador"] == "modelo" and 1 <= r["etapa"] <= 4 and abs(sum(r["probEtapas"].values()) - 1) < 0.02
    assert etapas.clasificar({"variablesModelo": None, "h": 60})["clasificador"] == "umbrales"


def test_alertas_por_vida_util_lectura_y_confianza():
    from app import alertas
    base = {"etapa": 4, "vidaUtilDias": 1, "clear": 5000, "clasificador": "modelo", "confianzaEtapa": 0.8,
            "variablesModelo": {"H_prom": 30.0, "S_prom": 0.55}}
    tipos = lambda s: [a["tipo"] for a in alertas.de_sesion(s)]
    assert tipos(base) == ["vender_hoy"] and alertas.de_sesion(base)[0]["nivel"] == "critica"
    assert tipos({**base, "etapa": 3, "vidaUtilDias": 3}) == ["vender_pronto"]
    assert tipos({**base, "etapa": 1, "vidaUtilDias": 8}) == []
    # MADURO3 del 8-dic: H 96° y S 0,08 no son de banano; sin banano el Clear cae a ~70
    atipica = {**base, "vidaUtilDias": 8, "clear": 70, "variablesModelo": {"H_prom": 96.4, "S_prom": 0.08}}
    a = alertas.de_sesion(atipica)
    assert [x["tipo"] for x in a] == ["lectura_atipica"] and "luz" in a[0]["mensaje"] and "gris" in a[0]["mensaje"]
    assert tipos({**base, "vidaUtilDias": 8, "confianzaEtapa": 0.36}) == ["confianza_baja"]
    assert tipos({**base, "vidaUtilDias": 8, "errorDecision": "sin LLM"}) == ["sin_recomendacion"]


def test_alertas_activas_y_sensor_en_modo_simulado():
    from app import servicio
    antes = servicio.settings.fuente_datos
    object.__setattr__(servicio.settings, "fuente_datos", "simulada")  # settings es inmutable
    try:
        servicio.invalidar()
        servicio.medir("ALERTA-1")
        r = servicio.alertas_activas()
        assert r["sensor"]["enLinea"] and r["sensor"]["simulada"]
        assert all(a["bananoId"] == "ALERTA-1" for a in r["alertas"])
        niveles = [a["nivel"] for a in r["alertas"]]
        assert niveles == sorted(niveles, key=lambda n: {"critica": 0, "aviso": 1}[n])
        assert isinstance(servicio.sesiones_de("ALERTA-1")[-1]["alertas"], list)
    finally:
        object.__setattr__(servicio.settings, "fuente_datos", antes)
        servicio.invalidar()


def test_aviso_al_sensor_texto_y_una_sola_vez(monkeypatch):
    from app import actuador
    assert actuador.texto_pantalla("DEMO-MADURO", "Vender o procesar hoy") == "ALERT DEMO-MADURO: Vender o procesar hoy"
    assert actuador.texto_pantalla("X", "Lectura atípica").endswith("Lectura atipica")   # sin tildes para la pantalla
    enviados = []
    monkeypatch.setattr(actuador, "configurado", lambda: True)
    monkeypatch.setattr(actuador, "enviar", lambda t: enviados.append(t) or True)
    monkeypatch.setattr(actuador.threading, "Thread", lambda target, args, daemon: type("T", (), {"start": lambda s: target(*args)})())
    alertas = [{"id": "vender_hoy:B1-1", "nivel": "critica", "bananoId": "B1", "titulo": "Vender o procesar hoy"},
               {"id": "vender_pronto:B2-1", "nivel": "aviso", "bananoId": "B2", "titulo": "Vender esta semana"}]
    actuador.avisar_criticas(alertas)
    actuador.avisar_criticas(alertas)                                            # la segunda vez no se repite
    assert enviados == ["ALERT B1: Vender o procesar hoy"] and actuador.enviada("vender_hoy:B1-1")
