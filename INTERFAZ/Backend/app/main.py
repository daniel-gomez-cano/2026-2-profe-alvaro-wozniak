import logging
import re

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from . import actuador, almacen, chat, db, llm, servicio
from .config import settings

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("bananin.api")

app = FastAPI(title="Bananín API", version="0.2.0")
app.add_middleware(CORSMiddleware, allow_origins=list(settings.cors_origins), allow_methods=["GET", "POST"], allow_headers=["Content-Type"])

ID_VALIDO = re.compile(r"^[\w\- ]{1,40}$")


class Pregunta(BaseModel):
    bananoId: str = Field(max_length=40)
    mensaje: str = Field(min_length=1, max_length=500)


class Medicion(BaseModel):
    dispositivo: str | None = Field(default=None, max_length=40)


class Aviso(BaseModel):
    bananoId: str = Field(min_length=1, max_length=40)
    titulo: str = Field(min_length=1, max_length=60)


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
    base = "no se usa (datos simulados)" if servicio.simulado() else ("ok" if db.hay_conexion() else "sin conexión")
    return {"api": "ok", "fuente_datos": settings.fuente_datos, "base_de_datos": base,
            "llm": {"proveedor": settings.llm_proveedor, "modelo": settings.llm_modelo, "configurado": llm.disponible()},
            "uso_llm": almacen.uso_llm(),
            "aviso_sensor": {"configurado": actuador.configurado(), "ultimo": actuador.ultimo}}


@app.post("/api/dispositivo/aviso")
def aviso_al_sensor(a: Aviso):
    """Control remoto: muestra un aviso en la pantalla OLED del nodo sensor durante 60 s."""
    if not actuador.configurado():
        raise HTTPException(409, "El aviso al sensor no está configurado (MQTT_HOST y MQTT_ALERTA_TOPICO en el .env)")
    texto = actuador.texto_pantalla(a.bananoId, a.titulo)
    if not actuador.enviar(texto):
        raise HTTPException(502, f"No se pudo enviar el aviso al sensor: {actuador.ultimo['error']}")
    return {"enviado": True, "texto": texto}


@app.get("/api/sensor")
def sensor():
    try:
        return servicio.sensor_en_vivo()
    except Exception:
        log.exception("Error al leer el sensor")
        raise HTTPException(503, "No se pudo consultar la base de datos")


@app.get("/api/alertas")
def alertas_activas():
    try:
        return servicio.alertas_activas()
    except Exception:
        log.exception("Error al calcular las alertas")
        raise HTTPException(503, "No se pudo consultar la base de datos")


@app.get("/api/bananos")
def listar_bananos():
    return _datos()


@app.get("/api/bananos/{banano_id}/sesiones")
def sesiones_banano(banano_id: str):
    lista = _datos(banano_id)
    if lista is None:
        raise HTTPException(404, "Banano no encontrado")
    return lista


@app.post("/api/bananos/{banano_id}/medir")
def medir_banano(banano_id: str, m: Medicion | None = None):
    banano_id = banano_id.strip()
    if not ID_VALIDO.match(banano_id):
        raise HTTPException(422, "El ID del banano solo admite letras, números, espacios y guiones (máximo 40)")
    try:
        return servicio.medir(banano_id, m.dispositivo if m else None)
    except HTTPException:
        raise
    except Exception:
        log.exception("Error al registrar la medición")
        raise HTTPException(503, "No se pudo registrar la medición")


@app.post("/api/chat")
def preguntar(p: Pregunta):
    lista = _datos(p.bananoId)
    if lista is None:
        raise HTTPException(404, "Banano no encontrado")
    return {"respuesta": chat.responder(p.bananoId, p.mensaje, lista)}
