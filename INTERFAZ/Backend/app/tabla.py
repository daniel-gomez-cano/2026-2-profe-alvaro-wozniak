import json
from functools import lru_cache
from .config import settings

CATALOGO = ("vender_local", "enviar_lejos", "procesar", "descartar")
ETIQUETAS = {"vender_local": "vender local", "enviar_lejos": "enviar lejos", "procesar": "procesar", "descartar": "descartar"}


@lru_cache(maxsize=1)
def cargar() -> dict:
    return json.loads(settings.tabla_path.read_text(encoding="utf-8"))


def fila(etapa: int, tabla: dict | None = None) -> dict:
    return (tabla or cargar())["etapas"][str(etapa)]
