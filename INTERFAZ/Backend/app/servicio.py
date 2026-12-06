import copy
import threading
import time
from datetime import datetime, timedelta, timezone

from . import db, decision, etapas, sesiones, tabla
from .config import settings
from .consultas import SQL_SESIONES

_lock = threading.Lock()
_cache: dict = {"t": 0.0, "datos": {}}


def _cargar() -> dict[str, list[dict]]:
    """Sesiones de todos los bananos, con cache corto para no consultar la base en cada sondeo."""
    with _lock:
        if time.time() - _cache["t"] < settings.cache_seg and _cache["t"]:
            return _cache["datos"]
        d = settings.divisor_tiempo
        desde = (datetime.now(timezone.utc) - timedelta(days=settings.dias_historial)).timestamp() * d
        filas = db.consultar(SQL_SESIONES, {"desde": desde, "gap": settings.sesion_gap_seg * d,
                                            "min_tomas": settings.min_tomas, "cov_var": settings.cov_variable})
        datos = sesiones.construir(filas, sesiones.cargar_bananos(settings.bananos_path), d)
        for lista in datos.values():
            for s in lista:
                s["etapa"] = etapas.clasificar(s)
        _cache.update(t=time.time(), datos=datos)
        return datos


def bananos() -> list[str]:
    return sorted(_cargar())


def sesiones_de(banano: str) -> list[dict] | None:
    """Sesiones listas para el front, con la decision. Solo la ultima pasa por el LLM; las anteriores
    usan la tabla de contexto para no gastar cuota en todo el historial."""
    datos = _cargar()
    if banano not in datos:
        return None
    lista = copy.deepcopy(datos[banano])
    for i, s in enumerate(lista):
        s["vidaUtilDias"] = tabla.fila(s["etapa"])["vida_util_dias"]
        s.update(decision.con_llm(s) if i == len(lista) - 1 else decision.por_tabla(s["etapa"]))
    return lista
