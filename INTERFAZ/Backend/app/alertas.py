"""Alertas del dashboard (rúbrica PI2: «generación de alertas»).

Solo se alerta sobre lo que el sistema sabe con respaldo:
- los días de vida útil (tabla de contexto validada por el cliente y el bodeguero, RF19);
- la confianza del clasificador;
- lecturas que no parecen de un banano (rangos del dataset de captura);
- que el LLM no haya dado recomendación o que las reglas la hayan corregido;
- que el sensor deje de enviar datos.
No hay alerta por «gas alto»: en el dataset el índice del MQ-135 no separa las etapas."""
from .config import settings

ORDEN = {"critica": 0, "aviso": 1, "info": 2}


def _a(nivel: str, tipo: str, titulo: str, mensaje: str) -> dict:
    return {"nivel": nivel, "tipo": tipo, "titulo": titulo, "mensaje": mensaje}


def de_sesion(s: dict) -> list[dict]:
    """Alertas de una sesión ya clasificada y con su decisión (o la de la tabla)."""
    out = []
    etapa, dias = s.get("etapa"), s.get("vidaUtilDias")
    if dias is not None and dias <= settings.alerta_dias_critico:
        out.append(_a("critica", "vender_hoy", "Vender o procesar hoy",
                      f"Le queda cerca de {dias} día de vida útil (etapa E{etapa}). Ya no aguanta transporte: "
                      "plaza del día o industria."))
    elif dias is not None and dias <= settings.alerta_dias_pronto:
        out.append(_a("aviso", "vender_pronto", "Vender esta semana",
                      f"Le quedan unos {dias} días (etapa E{etapa}): ya no aguanta un viaje largo. "
                      "Priorícelo en la central mayorista o la plaza."))

    v = s.get("variablesModelo") or {}
    h, sat, clear = v.get("H_prom"), v.get("S_prom"), s.get("clear")
    motivos = []
    if clear is not None and clear < settings.alerta_clear_min:
        motivos.append("casi no llega luz reflejada al sensor")
    if h is not None and not 10 <= h <= 80:
        motivos.append(f"el tono ({h:.0f}°) no corresponde a un banano")
    if sat is not None and sat < 0.25:
        motivos.append("el color es casi gris")
    if motivos:
        out.append(_a("aviso", "lectura_atipica", "Lectura atípica",
                      "Revise que el banano esté pegado al sensor y repita la medición: " + "; ".join(motivos) + "."))

    conf = s.get("confianzaEtapa")
    if s.get("clasificador") == "modelo" and conf is not None and conf < settings.alerta_confianza_min:
        out.append(_a("aviso", "confianza_baja", "Confianza baja",
                      f"El modelo tiene solo {round(conf * 100)} % de confianza en la etapa E{etapa}: "
                      "confírmela a ojo antes de despachar."))
    elif s.get("clasificador") == "umbrales":
        out.append(_a("info", "umbrales", "Clasificación provisional",
                      "El modelo no estaba disponible: la etapa sale de umbrales de color."))

    if s.get("errorDecision"):
        out.append(_a("aviso", "sin_recomendacion", "Sin recomendación del LLM", s["errorDecision"]))
    elif s.get("corregidaPorReglas"):
        out.append(_a("info", "corregida", "Corregida por reglas",
                      f"Las reglas cambiaron la sugerencia del LLM: {s.get('motivoCorreccion') or 'opción no permitida'}."))
    return sorted(out, key=lambda a: ORDEN[a["nivel"]])


def de_sensor(sensor: dict) -> list[dict]:
    if sensor.get("simulada") or sensor.get("enLinea"):
        return []
    seg = sensor.get("segundos")
    cuando = f"hace {seg // 60} min" if seg is not None else "todavía"
    return [_a("aviso", "sensor", "Sensor sin datos",
               f"No llegan lecturas del sensor ({cuando}). Revise la ESP32, el Wi-Fi y el broker.")]
