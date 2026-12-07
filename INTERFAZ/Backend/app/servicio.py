import copy
import threading
import time
from datetime import datetime, timedelta, timezone

from fastapi import HTTPException

from . import almacen, db, decision, etapas, sesiones, simulador
from .config import settings
from .consultas import SQL_MEDICION, SQL_SESIONES, SQL_ULTIMO_DISPOSITIVO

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
                s["etapa"] = etapas.clasificar(s)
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
    return lista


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
