"""Clasificador de etapa (E1-E4, nombres de la guía de etiquetado).
Usa el modelo del cuaderno PI2/Banano-iot/Modelado/Bananin.ipynb (Random Forest, color + MQ-135, exactitud 0,58 y
±1 etapa 0,95 en validación agrupada por banano), exportado en datos/modelo_banano.joblib.
Si el archivo no está o la sesión no trae las variables, usa umbrales de tono H (provisionales, acierto 0,57)."""
import logging
import warnings
from pathlib import Path

from .config import RAIZ, settings
from .variables import FEATURES

log = logging.getLogger("bananin.etapas")

# (H mínimo, etapa): más verde = H mayor
UMBRALES_H = [(52.0, 1), (48.0, 2), (44.0, 3)]
_modelo: dict | None = None
_cargado = False
_memo: dict = {}  # la misma sesión (mismo id y número de tomas) no se vuelve a clasificar


def etapa_por_color(h: float) -> int:
    for minimo, etapa in UMBRALES_H:
        if h >= minimo:
            return etapa
    return 4


def modelo() -> dict | None:
    """{'modelo': Pipeline, 'features': [...], 'set': ...} o None si no hay modelo."""
    global _modelo, _cargado
    if not _cargado:
        _cargado = True
        ruta = Path(settings.modelo_path) if settings.modelo_path else RAIZ / "datos" / "modelo_banano.joblib"
        if settings.modelo_path.lower() != "ninguno" and ruta.exists():
            import joblib
            _modelo = joblib.load(ruta)
            try:  # una sola predicción a la vez: con varios hilos cada llamada es más lenta
                _modelo["modelo"].set_params(m__n_jobs=1)
            except ValueError:
                pass
            log.info("Clasificador cargado: %s (%s)", ruta.name, _modelo.get("set"))
    return _modelo


def clasificar(s: dict) -> dict:
    """Devuelve {etapa, clasificador, confianzaEtapa, probEtapas}."""
    clave = (s.get("id"), s.get("tomas"))
    if clave[0] and clave in _memo:
        return _memo[clave]
    r = _clasificar(s)
    if clave[0]:
        _memo[clave] = r
    return r


def _clasificar(s: dict) -> dict:
    m = modelo()
    v = s.get("variablesModelo")
    if m and v and v.get("r_prom") is not None:
        import numpy as np
        x = np.array([[np.nan if v.get(f) is None else v[f] for f in m["features"]]], dtype=float)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")  # el pipeline se entrenó con nombres de columnas
            p = m["modelo"].predict_proba(x)[0]
        clases = [int(c) for c in m["modelo"].classes_]
        i = int(np.argmax(p))
        return {"etapa": clases[i], "clasificador": "modelo", "confianzaEtapa": round(float(p[i]), 2),
                "probEtapas": {str(c): round(float(q), 2) for c, q in zip(clases, p)}}
    return {"etapa": etapa_por_color(s["h"]), "clasificador": "umbrales", "confianzaEtapa": None, "probEtapas": None}
