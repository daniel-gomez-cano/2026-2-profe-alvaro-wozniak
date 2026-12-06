import json
import logging
import re
import threading
import time
from typing import Callable, Literal

from pydantic import BaseModel, Field, ValidationError

from . import almacen, llm, reglas, tabla

log = logging.getLogger("bananin.decision")
_lock = threading.Lock()
_fallos: dict[str, tuple[float, str]] = {}
ESPERA_TRAS_FALLO_SEG = 120  # no reintentar al LLM en cada sondeo del front


class Salida(BaseModel):
    """Esquema fijo de la respuesta del LLM (RF17)."""
    accion: Literal["vender_local", "enviar_lejos", "procesar", "descartar"]
    justificacion: str = Field(max_length=300)
    confianza: float = Field(ge=0, le=1)
    valor_estimado_cop: float = Field(ge=0)


SYSTEM = (
    "Eres el asistente de decisión de un sistema que recomienda el destino de un lote de bananos. "
    "Recibes la etapa de maduración (1 a 4), la vida útil restante, un índice relativo de compuestos orgánicos volátiles "
    "(solo contexto, no es un diagnóstico) y una tabla de contexto. Elige UN destino del catálogo "
    "[vender_local, enviar_lejos, procesar, descartar] usando solo la tabla; no inventes datos. "
    "Responde ÚNICAMENTE con un JSON con las claves: accion, justificacion (español claro, máximo 300 caracteres), "
    "confianza (0 a 1) y valor_estimado_cop (COP por kg, entre 0 y el precio de referencia de la tabla para esa etapa)."
)


def _extraer_json(texto: str) -> dict:
    limpio = re.sub(r"^```(?:json)?|```$", "", texto.strip(), flags=re.M).strip()
    return json.loads(limpio[limpio.index("{"): limpio.rindex("}") + 1])


def _prompt(s: dict) -> str:
    t = tabla.cargar()
    f = tabla.fila(s["etapa"], t)
    return json.dumps({
        "etapa": s["etapa"], "nombre_etapa": f["nombre"], "vida_util_dias": f["vida_util_dias"],
        "indice_cov": s["covIndice"], "tabla_de_contexto": {"transporte_dias": t["transporte_dias"], "etapa": f},
    }, ensure_ascii=False)


def por_tabla(etapa: int) -> dict:
    """Decision sin LLM: la accion que la tabla define para la etapa."""
    f = tabla.fila(etapa)
    d = f["accion_tabla"]
    n = f["vida_util_dias"]
    dias = f"{n} día" if n == 1 else f"{n} días"
    return {"destino": d, "justificacion": f"Según la tabla de contexto, un banano en etapa {etapa} ({f['nombre'].lower()}) con "
                                           f"{dias} de vida útil se destina a: {tabla.ETIQUETAS[d]}.",
            "confianza": None, "valorCopKg": f["precio_cop_kg"][d], "corregidaPorReglas": False,
            "origenDecision": "tabla", "decisionOriginal": None, "motivoCorreccion": None, "errorDecision": None}


def sin_decision(motivo: str) -> dict:
    return {"destino": None, "justificacion": None, "confianza": None, "valorCopKg": None, "corregidaPorReglas": False,
            "origenDecision": None, "decisionOriginal": None, "motivoCorreccion": None, "errorDecision": motivo}


def _pedir(s: dict, llamar: Callable) -> Salida:
    """Pide la decision y reintenta una vez si no cumple el esquema (RF17)."""
    ultimo = None
    for _ in range(2):
        texto = llamar("decision", SYSTEM, _prompt(s), 400)
        try:
            return Salida(**_extraer_json(texto))
        except (ValueError, ValidationError) as e:
            ultimo = e
            log.warning("Respuesta del LLM fuera del esquema: %s", e)
    raise ValueError(f"La respuesta del LLM no cumplió el esquema: {ultimo}")


def con_llm(s: dict, llamar: Callable = llm.llamar) -> dict:
    """Decision de la sesion: LLM + capa de reglas. Se calcula una sola vez por sesion."""
    with _lock:
        guardada = almacen.leer_decision(s["id"])
        if guardada:
            return guardada
        if not llm.disponible() and llamar is llm.llamar:
            return por_tabla(s["etapa"])
        previo = _fallos.get(s["id"])
        if previo and time.time() - previo[0] < ESPERA_TRAS_FALLO_SEG:
            return sin_decision(previo[1])
        try:
            salida = _pedir(s, llamar)
        except Exception as e:
            log.exception("Fallo la decision del LLM para %s", s["id"])
            _fallos[s["id"]] = (time.time(), "No se pudo obtener una recomendación válida del LLM.")
            return sin_decision(_fallos[s["id"]][1])
        final = reglas.aplicar(s["etapa"], salida.accion, salida.valor_estimado_cop)
        decision = {**final, "justificacion": salida.justificacion, "confianza": salida.confianza,
                    "origenDecision": "reglas" if final["corregidaPorReglas"] else "llm", "errorDecision": None}
        if final["corregidaPorReglas"]:
            decision["justificacion"] = (f"{salida.justificacion} (Corregida por reglas: {final['motivoCorreccion']}.)")[:400]
        almacen.guardar_decision(s["id"], decision)
        return decision
