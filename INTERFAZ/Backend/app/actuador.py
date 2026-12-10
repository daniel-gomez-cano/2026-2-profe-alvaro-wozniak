"""Aviso en la pantalla OLED del nodo sensor: control remoto del dispositivo (rúbrica PI2).

El firmware (PI2/iot-mqtt-tls) está suscrito a <país>/<estado>/<ciudad>/<id>/<usuario>/in y muestra en su
pantalla, durante 60 s, cualquier mensaje que contenga «ALERT». La API publica ahí cada alerta crítica nueva
y deja enviar un aviso a mano desde el dashboard. Solo se activa si MQTT_HOST y MQTT_ALERTA_TOPICO están en el .env.
"""
import logging
import ssl
import threading
import time
import unicodedata

from .config import settings

log = logging.getLogger("bananin.actuador")
_lock = threading.Lock()
_enviadas: dict[str, float] = {}          # id de alerta → hora en que se envió
ultimo: dict = {"texto": None, "ok": None, "hora": None, "error": None}


def configurado() -> bool:
    return bool(settings.mqtt_host and settings.mqtt_alerta_topico)


def texto_pantalla(banano: str, titulo: str) -> str:
    """La fuente de la pantalla no tiene tildes: se quitan. Debe contener ALERT para que la placa lo muestre."""
    t = f"ALERT {banano}: {titulo}"
    return unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode()[:80]


def publicar(texto: str) -> bool:
    """Publica con QoS 1 y espera la confirmación del broker (máximo 8 s)."""
    import paho.mqtt.client as mqtt
    c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=settings.mqtt_client_id)
    if settings.mqtt_usuario:
        c.username_pw_set(settings.mqtt_usuario, settings.mqtt_clave)
    if settings.mqtt_tls:
        c.tls_set(cert_reqs=ssl.CERT_REQUIRED)   # certificados del sistema (Let's Encrypt)
    try:
        c.connect(settings.mqtt_host, settings.mqtt_puerto, keepalive=30)
        c.loop_start()
        info = c.publish(settings.mqtt_alerta_topico, texto, qos=1)
        info.wait_for_publish(timeout=8)
        return info.is_published()
    finally:
        c.loop_stop()
        c.disconnect()


def enviar(texto: str) -> bool:
    ok, error = False, None
    try:
        ok = publicar(texto)
        if not ok:
            error = "El broker no confirmó el mensaje (¿usuario sin permiso de publicar en ese tópico?)"
    except Exception as e:  # red, TLS o credenciales
        error = str(e)
        log.warning("No se pudo enviar el aviso al sensor: %s", e)
    ultimo.update(texto=texto, ok=ok, hora=time.time(), error=error)
    return ok


def avisar_criticas(alertas: list[dict]) -> None:
    """Envía en segundo plano, una sola vez, cada alerta crítica nueva de un banano."""
    if not configurado():
        return
    for a in alertas:
        if a["nivel"] != "critica" or not a.get("bananoId"):
            continue
        with _lock:
            if a["id"] in _enviadas:
                continue
            _enviadas[a["id"]] = time.time()
        threading.Thread(target=enviar, args=(texto_pantalla(a["bananoId"], a["titulo"]),), daemon=True).start()


def enviada(alerta_id: str) -> bool:
    return alerta_id in _enviadas
