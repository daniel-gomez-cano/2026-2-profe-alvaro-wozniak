"""Clasificador de etapa (E1-E4).
PROVISIONAL: sin MODELO_PATH se usan umbrales de tono H. Se ajustaron con las 53 sesiones de
dataset_completo.csv (promedio de las 3 zonas): acierto exacto 0,57 frente a 0,47 de los umbrales
anteriores, parecido al Random Forest del cuaderno (0,58). Siguen siendo umbrales, no el modelo validado.
Para usar el modelo entrenado: guarda con joblib un pipeline que reciba [h, s, v, covIndice] y devuelva
1..4, y apunta MODELO_PATH a ese archivo."""
from .config import settings

# (H mínimo, etapa): más verde = H mayor
UMBRALES_H = [(52.0, 1), (48.0, 2), (44.0, 3)]
FEATURES = ("h", "s", "v", "covIndice")
_modelo = None


def etapa_por_color(h: float) -> int:
    for minimo, etapa in UMBRALES_H:
        if h >= minimo:
            return etapa
    return 4


def clasificar(s: dict) -> int:
    global _modelo
    if not settings.modelo_path:
        return etapa_por_color(s["h"])
    if _modelo is None:
        import joblib
        _modelo = joblib.load(settings.modelo_path)
    return max(1, min(4, int(_modelo.predict([[s[k] for k in FEATURES]])[0])))
