"""Decisión del destino (RF15–RF18). El código pone los números (días, valor, compradores) y la lista
de opciones permitidas; el LLM elige UNA opción de esa lista y escribe la justificación."""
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

CANALES = Literal["nacional_otra_ciudad", "mayorista", "plaza_mercado", "industria_alimentos", "banco_alimentos", "compost_animal"]


class Salida(BaseModel):
    """Esquema fijo de la respuesta del LLM (RF17)."""
    accion: Literal["vender_local", "enviar_lejos", "procesar", "descartar"]
    canal: CANALES
    justificacion: str = Field(min_length=1, max_length=300)
    confianza: float = Field(ge=0, le=1)


SYSTEM = (
    "Eres el módulo de decisión de Bananín, un sistema que ayuda a una bodega de banano del Valle del Cauca (Colombia) "
    "a decidir el destino de cada banano. Recibes la etapa de maduración (E1 verde, E2 verde con amarillo, E3 pintón, E4 maduro), los días de vida útil "
    "que le quedan (salen de una tabla: no los cambies), un índice relativo de gases (COV, solo contexto, no es un "
    "diagnóstico) y una lista CERRADA de opciones permitidas, cada una con su valor estimado y compradores. "
    "Elige UNA opción de la lista, la que mejor aproveche el banano antes de que se dañe. "
    "En etapa 4 (maduro) prefiere procesar, salvo que el índice de COV sea menor que 2,5 y quede al menos 1 día. "
    "Escribe la justificación en español sencillo para un bodeguero, máximo 300 caracteres: menciona la etapa, los días "
    "y por qué ese canal conviene. No inventes empresas, precios ni días. "
    'Responde SOLO con un JSON: {"accion": "...", "canal": "...", "justificacion": "...", "confianza": 0.0}'
)


def _extraer_json(texto: str) -> dict:
    limpio = re.sub(r"^```(?:json)?|```$", "", texto.strip(), flags=re.M).strip()
    limpio = re.sub(r"\\u(?![0-9a-fA-F]{4})", r"\\\\u", limpio)  # a veces el modelo escribe un \u incompleto
    return json.loads(limpio[limpio.index("{"): limpio.rindex("}") + 1], strict=False)


def _prompt(s: dict) -> str:
    f = tabla.fila(s["etapa"])
    ops = [{**o, "valor_cop_kg": tabla.precio(s["etapa"], o["canal"]),
            "compradores": [c["nombre"] for c in tabla.compradores(o["canal"])]} for o in tabla.opciones(s["etapa"])]
    return json.dumps({"etapa": s["etapa"], "nombre_etapa": f["nombre"], "vida_util_dias": f["vida_util_dias"],
                       "vida_util_rango_dias": f["vida_util_rango"], "indice_cov": s.get("covIndice"),
                       "confianza_del_clasificador": s.get("confianzaEtapa"), "probabilidad_por_etapa": s.get("probEtapas"),
                       "opciones_permitidas": ops}, ensure_ascii=False)


def completar(etapa: int, base: dict) -> dict:
    """Agrega los datos que pone el código: días, valor, nombre del canal y compradores."""
    f = tabla.fila(etapa)
    canal = base.get("canal")
    return {**base, "vidaUtilDias": f["vida_util_dias"], "vidaUtilRango": f["vida_util_rango"],
            "canalNombre": tabla.cargar()["canales"][canal]["nombre"] if canal else None,
            "valorCopKg": tabla.precio(etapa, canal) if canal else None,
            "compradores": tabla.compradores(canal) if canal else []}


def por_tabla(etapa: int) -> dict:
    """Decisión sin LLM: la opción preferida de la tabla para la etapa."""
    d = reglas.por_defecto(etapa)
    f = tabla.fila(etapa)
    n = f["vida_util_dias"]
    dias = f"{n} día" if n == 1 else f"{n} días"
    canal = tabla.cargar()["canales"][d["canal"]]["nombre"].lower()
    return completar(etapa, {
        "destino": d["accion"], "canal": d["canal"],
        "justificacion": f"Según la tabla de contexto, un banano en etapa {etapa} ({f['nombre'].lower()}) con {dias} "
                         f"de vida útil se destina a: {tabla.ETIQUETAS[d['accion']]} ({canal}).",
        "confianza": None, "corregidaPorReglas": False, "origenDecision": "tabla",
        "decisionOriginal": None, "motivoCorreccion": None, "errorDecision": None})


def sin_decision(motivo: str) -> dict:
    return {"destino": None, "canal": None, "canalNombre": None, "justificacion": None, "confianza": None,
            "valorCopKg": None, "compradores": [], "corregidaPorReglas": False, "origenDecision": None,
            "decisionOriginal": None, "motivoCorreccion": None, "errorDecision": motivo}


def pedir(s: dict, llamar: Callable = llm.llamar) -> Salida:
    """Pide la decisión y reintenta una vez si no cumple el esquema (RF17)."""
    ultimo = None
    for _ in range(2):
        texto = llamar("decision", SYSTEM, _prompt(s), 800, json_mode=True)
        try:
            salida = Salida(**_extraer_json(texto))
            if "\\u" in salida.justificacion:  # tildes rotas como \u00¡: se pide de nuevo
                raise ValueError("justificación con caracteres \\u rotos")
            return salida
        except (ValueError, ValidationError) as e:
            ultimo = e
            log.warning("Respuesta del LLM fuera del esquema: %s", e)
    raise ValueError(f"La respuesta del LLM no cumplió el esquema: {ultimo}")


def decidir(s: dict, llamar: Callable = llm.llamar) -> dict:
    """Una decisión nueva (sin caché): LLM + reglas. Lo usan con_llm y los scripts de evidencia."""
    salida = pedir(s, llamar)
    final = reglas.aplicar(s["etapa"], salida.accion, salida.canal)
    just = salida.justificacion
    if final["corregidaPorReglas"]:
        just = f"{just} (Corregida por reglas: {final['motivoCorreccion']}.)"[:400]
    return completar(s["etapa"], {**final, "justificacion": just, "confianza": salida.confianza,
                                  "origenDecision": "reglas" if final["corregidaPorReglas"] else "llm", "errorDecision": None})


def con_llm(s: dict, llamar: Callable = llm.llamar) -> dict:
    """Decisión de la sesión. Se calcula una sola vez y se guarda."""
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
            d = decidir(s, llamar)
        except Exception:
            log.exception("Falló la decisión del LLM para %s", s["id"])
            _fallos[s["id"]] = (time.time(), "No se pudo obtener una recomendación válida del LLM.")
            return sin_decision(_fallos[s["id"]][1])
        almacen.guardar_decision(s["id"], d)
        return d
