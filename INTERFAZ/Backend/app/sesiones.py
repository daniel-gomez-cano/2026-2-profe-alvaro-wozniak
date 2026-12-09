"""Logica pura (sin base de datos ni red): convierte filas agregadas en sesiones."""
import colorsys
import json
from datetime import datetime, timezone
from pathlib import Path

from .variables import FEATURES


def hsv(r: float, g: float, b: float, clear: float) -> tuple[float, float, float]:
    """H en grados, S y V en 0-1, a partir del promedio de la sesion (RF11 b).
    El tono no depende de la escala, asi que se normaliza por el canal maximo."""
    m = max(r, g, b)
    if m <= 0:
        return 0.0, 0.0, 0.0
    h, s, _ = colorsys.rgb_to_hsv(r / m, g / m, b / m)
    v = min(1.0, m / clear) if clear > 0 else 0.0
    return h * 360, s, v


def color_css(r: float, g: float, b: float) -> str:
    """Color aproximado solo para mostrar en pantalla."""
    m = max(r, g, b) or 1
    return "rgb({},{},{})".format(*(round(255 * c / m) for c in (r, g, b)))


def cargar_bananos(ruta: Path) -> list[dict]:
    try:
        return json.loads(ruta.read_text(encoding="utf-8")).get("bananos", [])
    except FileNotFoundError:
        return []


def _dt(valor: str | None) -> datetime | None:
    return datetime.fromisoformat(valor) if valor else None


def asignar_banano(device_id: str, ts: datetime, cfg: list[dict]) -> str | None:
    """Los datos del nodo no traen el ID del banano: se asigna por dispositivo y rango de fechas.
    Sin configuracion, cada dispositivo es un banano."""
    if not cfg:
        return device_id
    for c in cfg:
        if c["device_id"] != device_id:
            continue
        desde, hasta = _dt(c.get("desde")), _dt(c.get("hasta"))
        if (desde is None or ts >= desde) and (hasta is None or ts <= hasta):
            return c["id"]
    return None


def construir(filas: list[dict], cfg_bananos: list[dict], divisor: int) -> dict[str, list[dict]]:
    """filas: salida de SQL_SESIONES. Devuelve {banano: [sesion, ...]} en orden cronologico."""
    resultado: dict[str, list[dict]] = {}
    for f in sorted(filas, key=lambda f: float(f["t0"])):
        inicio = datetime.fromtimestamp(float(f["t0"]) / divisor, tz=timezone.utc)
        banano = asignar_banano(str(f["device_id"]), inicio, cfg_bananos)
        if banano is None:
            continue
        r, g, b, c = (float(f[k]) for k in ("r", "g", "b", "c"))
        h, s, v = hsv(r, g, b, c)
        esc = 255 if max(r, g, b) <= 1 else 1  # la ESP32 envía el color normalizado (0–1): se muestra en 0–255
        resultado.setdefault(banano, []).append({
            "id": f"{banano}-{inicio:%Y%m%d%H%M%S}",
            "bananoId": banano,
            "fecha": inicio.isoformat(),
            "tomas": int(f["tomas"]),
            "r": round(r * esc), "g": round(g * esc), "b": round(b * esc), "clear": round(c),
            "color": color_css(r, g, b),
            "h": round(h, 1), "s": round(s, 3), "v": round(v, 3),
            "covIndice": round(float(f["cov"]), 2),
            "variablesModelo": {k: (None if f.get(k) is None else float(f[k])) for k in FEATURES} if "r_prom" in f else None,
        })
    for lista in resultado.values():
        _velocidades(lista)
    return resultado


def _velocidades(lista: list[dict]) -> None:
    """RF11 c, d, f: horas desde la primera sesion y cambio por hora entre sesiones consecutivas."""
    primera = datetime.fromisoformat(lista[0]["fecha"])
    previa = None
    for s in lista:
        t = datetime.fromisoformat(s["fecha"])
        s["horasDesdeInicio"] = round((t - primera).total_seconds() / 3600, 2)
        horas = (t - datetime.fromisoformat(previa["fecha"])).total_seconds() / 3600 if previa else 0
        s["velocidadH"] = round((s["h"] - previa["h"]) / horas, 3) if previa and horas > 0 else None
        s["velocidadCov"] = round((s["covIndice"] - previa["covIndice"]) / horas, 4) if previa and horas > 0 else None
        previa = s
