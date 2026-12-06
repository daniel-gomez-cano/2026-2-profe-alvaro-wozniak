"""Capa de reglas (RF18): valida la decision del LLM y bloquea las absurdas."""
from .tabla import CATALOGO, cargar, fila


def aplicar(etapa: int, accion: str, valor: float, tabla: dict | None = None) -> dict:
    """Devuelve la decision final. Si se corrige, conserva lo que habia propuesto el LLM."""
    tabla = tabla or cargar()
    f = fila(etapa, tabla)
    precios = f["precio_cop_kg"]
    motivo = None
    if accion not in CATALOGO:
        motivo = "la acción no está en el catálogo"
    elif accion not in f["destinos_permitidos"]:
        motivo = f"el destino no cumple la calidad mínima de la etapa {etapa}"
    elif tabla["transporte_dias"][accion] > f["vida_util_dias"]:
        motivo = "el transporte dura más que la vida útil restante"

    if motivo:
        destino = f["accion_tabla"]
        return {"destino": destino, "valorCopKg": precios[destino], "corregidaPorReglas": True,
                "motivoCorreccion": motivo, "decisionOriginal": {"accion": accion, "valor_estimado_cop": valor}}
    if not 0 <= valor <= max(precios.values()):
        return {"destino": accion, "valorCopKg": precios[accion], "corregidaPorReglas": True,
                "motivoCorreccion": "el valor estimado estaba fuera del rango de la tabla",
                "decisionOriginal": {"accion": accion, "valor_estimado_cop": valor}}
    return {"destino": accion, "valorCopKg": valor, "corregidaPorReglas": False,
            "motivoCorreccion": None, "decisionOriginal": None}
