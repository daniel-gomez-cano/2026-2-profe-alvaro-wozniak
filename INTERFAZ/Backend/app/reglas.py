"""Capa de reglas (RF18): valida lo que propone el LLM y lo corrige si no cumple la tabla.
(a) el transporte más el margen no puede superar la vida útil; (b) el canal debe recibir esa etapa;
(c) solo valen acciones y canales del catálogo, y el canal debe corresponder a la acción."""
from . import tabla as tb


def por_defecto(etapa: int, t: dict | None = None) -> dict:
    t = t or tb.cargar()
    canal = tb.fila(etapa, t)["canal_preferido"]
    if tb.motivo_bloqueo(etapa, canal, t):  # por si la tabla se edita mal
        canal = tb.opciones(etapa, t)[0]["canal"]
    return {"accion": t["canales"][canal]["accion"], "canal": canal}


def aplicar(etapa: int, accion: str, canal: str, t: dict | None = None) -> dict:
    """Devuelve {destino, canal, corregidaPorReglas, motivoCorreccion, decisionOriginal}."""
    t = t or tb.cargar()
    motivo = None
    if accion not in tb.CATALOGO:
        motivo = "la acción no está en el catálogo"
    elif canal not in t["canales"]:
        motivo = "el canal no está en el catálogo"
    elif t["canales"][canal]["accion"] != accion:
        motivo = "el canal no corresponde a la acción elegida"
    else:
        motivo = tb.motivo_bloqueo(etapa, canal, t)
    if motivo:
        d = por_defecto(etapa, t)
        return {"destino": d["accion"], "canal": d["canal"], "corregidaPorReglas": True, "motivoCorreccion": motivo,
                "decisionOriginal": {"accion": accion, "canal": canal}}
    return {"destino": accion, "canal": canal, "corregidaPorReglas": False, "motivoCorreccion": None, "decisionOriginal": None}
