"""Tabla de contexto (RF19) y directorio de compradores. Los números salen de aquí, nunca del LLM."""
import json
from functools import lru_cache

from .config import settings

CATALOGO = ("vender_local", "enviar_lejos", "procesar", "descartar")
ETIQUETAS = {"vender_local": "vender local", "enviar_lejos": "enviar lejos", "procesar": "procesar", "descartar": "descartar"}


@lru_cache(maxsize=1)
def cargar() -> dict:
    return json.loads(settings.tabla_path.read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def cargar_compradores() -> dict:
    try:
        return json.loads(settings.compradores_path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {"compradores": [], "orden_ciudades": []}


def fila(etapa: int, tabla: dict | None = None) -> dict:
    return (tabla or cargar())["etapas"][str(etapa)]


def motivo_bloqueo(etapa: int, canal: str, tabla: dict | None = None) -> str | None:
    """None si el canal está permitido para la etapa; si no, el motivo en palabras (sirve para el chat)."""
    t = tabla or cargar()
    c = t["canales"].get(canal)
    if c is None:
        return "el canal no está en el catálogo"
    if etapa not in c["etapas"]:
        return f"el canal «{c['nombre']}» no recibe bananos en etapa {etapa}"
    vida = fila(etapa, t)["vida_util_dias"]
    necesita = c["transporte_dias"] + t["margen_seguridad_dias"]
    if necesita > vida:
        return f"el transporte más el margen ({necesita} días) supera la vida útil restante ({vida} días)"
    return None


def opciones(etapa: int, tabla: dict | None = None) -> list[dict]:
    """Combinaciones {accion, canal} permitidas por las reglas para la etapa."""
    t = tabla or cargar()
    return [{"accion": c["accion"], "canal": k, "nombre": c["nombre"]}
            for k, c in t["canales"].items() if motivo_bloqueo(etapa, k, t) is None]


def precio(etapa: int, canal: str, tabla: dict | None = None) -> int:
    t = tabla or cargar()
    v = t["precio_base_cop_kg"]["valor"] * fila(etapa, t)["factor_precio"] * t["canales"][canal]["factor_precio"]
    return int(round(v / 10) * 10)


def compradores(canal: str, maximo: int = 3) -> list[dict]:
    """Hasta 3 compradores verificados del canal, primero los de las ciudades cercanas."""
    d = cargar_compradores()
    orden = {c: i for i, c in enumerate(d.get("orden_ciudades", []))}
    lista = [c for c in d["compradores"] if canal in c["canales"]]
    lista.sort(key=lambda c: orden.get(c["ciudad"], 99))
    return [{"nombre": c["nombre"], "ciudad": c["ciudad"], "fuente": c.get("fuente")} for c in lista[:maximo]]
