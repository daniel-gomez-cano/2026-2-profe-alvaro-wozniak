import copy
import threading
import time
from datetime import datetime, timedelta, timezone

from fastapi import HTTPException

from . import actuador, alertas, almacen, db, decision, etapas, sesiones, simulador
from .config import settings
from .consultas import SQL_MEDICION, SQL_SESIONES, SQL_ULTIMA_LECTURA, SQL_ULTIMO_DISPOSITIVO

_lock = threading.Lock()
_cache: dict = {"t": 0.0, "datos": {}}


def simulado() -> bool:
    return settings.fuente_datos == "simulada"


def _de_la_base() -> dict[str, list[dict]]:
    d = settings.divisor_tiempo
    desde = (datetime.now(timezone.utc) - timedelta(days=settings.dias_historial)).timestamp() * d
    filas = db.consultar(SQL_SESIONES, {"desde": desde, "gap": settings.sesion_gap_seg * d, "maxdur": settings.sesion_max_seg * d,
                                        "min_tomas": settings.min_tomas, "cov_var": settings.cov_variable})
    datos = sesiones.construir(filas, sesiones.cargar_bananos(settings.bananos_path), d)

    # Mediciones del botón: una sesión por medición terminada, con su propio ID de banano
    ahora = time.time()
    filas_m = []
    for m in almacen.mediciones():
        if m["hasta"] > ahora or not m["device_id"]:
            continue
        r = db.consultar(SQL_MEDICION, {"device": m["device_id"], "desde": m["desde"] * d, "hasta": m["hasta"] * d,
                                        "cov_var": settings.cov_variable})
        if r and r[0]["tomas"] >= settings.medicion_min_tomas:
            filas_m.append({**r[0], "device_id": m["banano"]})
    for banano, lista in sesiones.construir(filas_m, [], d).items():
        datos[banano] = sorted(datos.get(banano, []) + lista, key=lambda s: s["fecha"])
    return datos


def _cargar() -> dict[str, list[dict]]:
    """Sesiones de todos los bananos, con caché corta para no consultar en cada sondeo."""
    with _lock:
        if _cache["t"] and time.time() - _cache["t"] < settings.cache_seg:
            return _cache["datos"]
        datos = simulador.cargar(almacen.mediciones()) if simulado() else _de_la_base()
        for banano in list(datos):
            datos[banano] = datos[banano][-settings.max_sesiones:]
            for s in datos[banano]:
                s.update(etapas.clasificar(s))
        _cache.update(t=time.time(), datos=datos)
        return datos


def invalidar() -> None:
    with _lock:
        _cache["t"] = 0.0


def bananos() -> list[str]:
    datos = _cargar()
    # Primero los que tienen la medición más reciente
    return sorted(datos, key=lambda b: datos[b][-1]["fecha"] if datos[b] else "", reverse=True)


def sesiones_de(banano: str) -> list[dict] | None:
    """Sesiones listas para el front, con la decisión. Solo la última pasa por el LLM; las anteriores
    usan la tabla de contexto para no gastar cuota en todo el historial."""
    datos = _cargar()
    if banano not in datos:
        return None
    lista = copy.deepcopy(datos[banano])
    for i, s in enumerate(lista):
        s.update(decision.con_llm(s) if i == len(lista) - 1 else decision.por_tabla(s["etapa"]))
        s["alertas"] = alertas.de_sesion(s)
    return lista


def sensor_en_vivo() -> dict:
    """Última toma del sensor: si está en línea, hace cuántos segundos y qué leyó (indicador «en vivo»)."""
    if simulado():
        return {"enLinea": True, "simulada": True, "segundos": 0, "dispositivo": "simulado", "lectura": None}
    filas = db.consultar(SQL_ULTIMA_LECTURA, {})
    if not filas:
        return {"enLinea": False, "simulada": False, "segundos": None, "dispositivo": None, "lectura": None}
    val = {f["name"]: float(f["v"]) for f in filas}
    seg = max(0, int(time.time() - float(filas[0]["t"]) / settings.divisor_tiempo))
    lectura = None
    if all(k in val for k in ("tcs_r", "tcs_g", "tcs_b")):
        r, g, b = val["tcs_r"], val["tcs_g"], val["tcs_b"]
        esc = 255 if max(r, g, b) <= 1 else 1
        lectura = {"r": round(r * esc), "g": round(g * esc), "b": round(b * esc),
                   "clear": round(val["tcs_c"]) if "tcs_c" in val else None,
                   "h": round(val["tcs_h"], 1) if "tcs_h" in val else None,
                   "gas": round(val["mq135_ratio"], 2) if "mq135_ratio" in val else None,
                   "color": sesiones.color_css(r, g, b)}
    return {"enLinea": seg <= settings.sensor_en_linea_seg, "simulada": False, "segundos": seg,
            "dispositivo": filas[0]["device_id"], "lectura": lectura}


def alertas_activas() -> dict:
    """Alertas de la última sesión de cada banano medido con el botón, más la del sensor.
    Usa la decisión de la tabla (no llama al LLM) para no gastar cuota en cada sondeo."""
    datos = _cargar()
    medidos = {m["banano"] for m in almacen.mediciones()}
    lista = []
    for banano in medidos & set(datos):
        if not datos[banano]:
            continue
        s = copy.deepcopy(datos[banano][-1])
        s.update(decision.por_tabla(s["etapa"]))
        for a in alertas.de_sesion(s):
            if a["nivel"] != "info":
                lista.append({**a, "id": f"{a['tipo']}:{s['id']}", "bananoId": banano, "fecha": s["fecha"]})
    try:
        sensor = sensor_en_vivo()
    except Exception:
        sensor = {"enLinea": False, "simulada": False, "segundos": None, "dispositivo": None, "lectura": None}
    for a in alertas.de_sensor(sensor):
        lista.append({**a, "id": "sensor", "bananoId": None, "fecha": None})
    lista.sort(key=lambda a: a["fecha"] or "", reverse=True)   # las más recientes primero
    lista.sort(key=lambda a: alertas.ORDEN[a["nivel"]])        # y las críticas arriba (orden estable)
    actuador.avisar_criticas(lista)                            # las críticas nuevas van a la pantalla del sensor
    for a in lista:
        a["enviadaAlSensor"] = actuador.enviada(a["id"])
    return {"alertas": lista, "sensor": sensor, "avisoSensor": actuador.configurado()}


def medir(banano: str, device_id: str | None = None) -> dict:
    """Botón «Medir banano»: las lecturas de los próximos MEDICION_SEG segundos son de este banano."""
    ahora = float(int(time.time()))
    previas = [m["desde"] for m in almacen.mediciones() if m["banano"] == banano]
    if previas and ahora <= max(previas):  # dos clics en el mismo segundo darían el mismo ID de sesión
        ahora = max(previas) + 1
    if simulado():
        clave = simulador.elegir_grupo(banano, almacen.mediciones())
        almacen.guardar_medicion(banano, "simulado", ahora, ahora, clave)
        invalidar()
        return {"bananoId": banano, "listoEnSeg": 0, "simulada": True}
    if not device_id:
        r = db.consultar(SQL_ULTIMO_DISPOSITIVO, {})
        if not r:
            raise HTTPException(409, "No hay ningún sensor enviando datos")
        device_id = r[0]["device_id"]
    almacen.guardar_medicion(banano, device_id, ahora, ahora + settings.medicion_seg)
    invalidar()
    return {"bananoId": banano, "listoEnSeg": settings.medicion_seg, "simulada": False, "dispositivo": device_id}
