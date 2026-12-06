import logging

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from . import almacen, chat, db, servicio
from .config import settings

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("bananin.api")

app = FastAPI(title="Bananín API", version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=list(settings.cors_origins), allow_methods=["GET", "POST"], allow_headers=["Content-Type"])


class Pregunta(BaseModel):
    bananoId: str = Field(max_length=40)
    mensaje: str = Field(min_length=1, max_length=500)


def _datos(banano: str | None = None):
    try:
        return servicio.bananos() if banano is None else servicio.sesiones_de(banano)
    except HTTPException:
        raise
    except Exception:
        log.exception("Error al leer los datos")
        raise HTTPException(503, "No se pudo consultar la base de datos")


@app.get("/api/salud")
def salud():
    return {"api": "ok", "base_de_datos": "ok" if db.hay_conexion() else "sin conexión", "uso_llm": almacen.uso_llm()}


@app.get("/api/bananos")
def listar_bananos():
    return _datos()


@app.get("/api/bananos/{banano_id}/sesiones")
def sesiones_banano(banano_id: str):
    lista = _datos(banano_id)
    if lista is None:
        raise HTTPException(404, "Banano no encontrado")
    return lista


@app.post("/api/chat")
def preguntar(p: Pregunta):
    lista = _datos(p.bananoId)
    if lista is None:
        raise HTTPException(404, "Banano no encontrado")
    return {"respuesta": chat.responder(p.bananoId, p.mensaje, lista)}
